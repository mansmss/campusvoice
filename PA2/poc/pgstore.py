"""PostgreSQL storage, accounts and sessions for the CampusVoice prototype."""
import hashlib
import hmac
import re
import secrets
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row

from .core import CATEGORIES, STATES, breakdown, ordered, rank, rows, tokens
from .demo import Conflict, NotFound, field, flag

ROLES = ("student", "moderator", "administrator")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id serial PRIMARY KEY,
    username text NOT NULL UNIQUE,
    password_hash text,
    role text NOT NULL DEFAULT 'student'
        CHECK (role IN ('student', 'moderator', 'administrator')));
CREATE TABLE IF NOT EXISTS sessions (
    token_hash text PRIMARY KEY,
    user_id int NOT NULL REFERENCES users ON DELETE CASCADE,
    expires_at timestamptz NOT NULL);
CREATE TABLE IF NOT EXISTS reports (
    id serial PRIMARY KEY,
    author_id int NOT NULL REFERENCES users,
    title text NOT NULL, details text NOT NULL, location text NOT NULL, category text NOT NULL,
    state text NOT NULL DEFAULT 'Submitted',
    masked boolean NOT NULL DEFAULT false,
    hidden boolean NOT NULL DEFAULT false,
    urgent boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS votes (
    user_id int REFERENCES users ON DELETE CASCADE,
    report_id int REFERENCES reports ON DELETE CASCADE,
    PRIMARY KEY (user_id, report_id));
CREATE TABLE IF NOT EXISTS comments (
    id serial PRIMARY KEY,
    report_id int NOT NULL REFERENCES reports ON DELETE CASCADE,
    author_id int NOT NULL REFERENCES users,
    body text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS status_events (
    id serial PRIMARY KEY,
    report_id int NOT NULL REFERENCES reports ON DELETE CASCADE,
    actor_id int NOT NULL REFERENCES users,
    old_state text NOT NULL, new_state text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now());
"""


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + "$" + digest.hex()


def password_ok(password, stored):
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def credentials(data):
    name, password = data.get("username"), data.get("password")
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_]{3,30}", name):
        raise ValueError("Username: 3-30 Latin letters, digits or underscores.")
    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        raise ValueError("Password: 8-128 characters.")
    return name.lower(), password


class Store:
    def __init__(self, url):
        self.url = url

    def connect(self):
        # The block commits on success and rolls back on any exception.
        return psycopg.connect(self.url, row_factory=dict_row, client_encoding="utf8")

    def init(self):
        with self.connect() as db:
            db.execute(SCHEMA)
            if db.execute("SELECT count(*) AS n FROM reports").fetchone()["n"]:
                return
            # Synthetic reports, owned by an account that has no password and cannot log in.
            seed = db.execute("INSERT INTO users (username) VALUES ('demo_data') "
                              "ON CONFLICT (username) DO UPDATE SET username = EXCLUDED.username "
                              "RETURNING id").fetchone()["id"]
            for r in rows("cases.csv"):
                db.execute("INSERT INTO reports (author_id, title, details, location, category) "
                           "VALUES (%s, %s, %s, %s, %s)",
                           (seed, r["title"], r["details"], r["location"], r["category"]))

    # Accounts and sessions
    def register(self, data):
        name, password = credentials(data)
        try:
            with self.connect() as db:
                db.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                           (name, hash_password(password)))
        except psycopg.errors.UniqueViolation:
            raise Conflict("This username is already taken.") from None
        return self.login(data)

    def login(self, data):
        name, password = credentials(data)
        with self.connect() as db:
            user = db.execute("SELECT * FROM users WHERE username = %s", (name,)).fetchone()
            if not user or not user["password_hash"] or not password_ok(password, user["password_hash"]):
                raise PermissionError("Wrong username or password.")
            token = secrets.token_urlsafe(32)
            db.execute("DELETE FROM sessions WHERE expires_at < now()")
            db.execute("INSERT INTO sessions VALUES (%s, %s, now() + interval '1 day')",
                       (token_hash(token), user["id"]))
        return token

    def user(self, token):
        with self.connect() as db:
            return db.execute("SELECT u.id, u.username, u.role FROM sessions s "
                              "JOIN users u ON u.id = s.user_id "
                              "WHERE s.token_hash = %s AND s.expires_at > now()",
                              (token_hash(token),)).fetchone()

    def logout(self, token):
        with self.connect() as db:
            db.execute("DELETE FROM sessions WHERE token_hash = %s", (token_hash(token),))

    def set_role(self, name, role):
        if role not in ROLES:
            raise ValueError("Role must be one of: " + ", ".join(ROLES))
        with self.connect() as db:
            done = db.execute("UPDATE users SET role = %s WHERE username = %s "
                              "AND password_hash IS NOT NULL", (role, name.lower()))
            if not done.rowcount:
                raise ValueError("No such account.")

    # Reports
    def load(self, db, user, only=None):
        where, args = ("WHERE r.id = %s", (only,)) if only else ("", ())
        reports = db.execute("SELECT r.*, u.username FROM reports r "
                             f"JOIN users u ON u.id = r.author_id {where}", args).fetchall()
        out = []
        for r in reports:
            if r["hidden"] and user["role"] == "student":
                continue
            voters = [v["user_id"] for v in db.execute(
                "SELECT user_id FROM votes WHERE report_id = %s", (r["id"],))]
            item = {k: r[k] for k in ("id", "title", "details", "location", "category",
                                      "state", "urgent", "hidden")}
            item["days"] = (datetime.now(timezone.utc) - r["created_at"]).days
            item["author"] = ("Anonymous" if r["masked"] and user["role"] == "student"
                              else r["username"])
            item["votes"], item["voted"] = len(voters), user["id"] in voters
            item["breakdown"] = breakdown(len(voters), item["days"], r["category"], r["urgent"])
            item["score"] = sum(item["breakdown"].values())
            item["comments"] = [c["body"] for c in db.execute(
                "SELECT body FROM comments WHERE report_id = %s ORDER BY id", (r["id"],))]
            item["history"] = [
                {"from": e["old_state"], "to": e["new_state"], "by": "Administrator",
                 "at": e["created_at"].isoformat(timespec="seconds")}
                for e in db.execute("SELECT * FROM status_events WHERE report_id = %s ORDER BY id", (r["id"],))]
            out.append(item)
        return out

    def act(self, user, data):
        """Run one operation. The role comes from the session, never from the request."""
        op, student = data.get("op"), user["role"] == "student"
        with self.connect() as db:
            if op == "feed":
                return ordered(self.load(db, user))
            if op in ("create", "match"):
                if not student:
                    raise PermissionError("Only students submit reports.")
                category = data.get("category")
                if category not in CATEGORIES:
                    raise ValueError("Choose a category.")
                title, location = field(data, "title", 120), field(data, "location", 80)
                if op == "match":
                    items = {r["id"]: r for r in self.load(db, user)}
                    query = dict(title=title, location=location, category=category)
                    return [dict(items[i], match=round(score * 100),
                                 shared=sorted(tokens(title) & tokens(items[i]["title"])))
                            for i, score in rank(query, items.values())]
                key = db.execute(
                    "INSERT INTO reports (author_id, title, details, location, category, masked) "
                    "VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
                    (user["id"], title, field(data, "details", 1000), location, category,
                     flag(data, "masked"))).fetchone()["id"]
                return self.load(db, user, key)[0]
            key = data.get("id")
            row = None
            if type(key) is int and 0 < key < 2**31:
                # Lock the report so that two administrators cannot advance it at once.
                row = db.execute("SELECT * FROM reports WHERE id = %s FOR UPDATE", (key,)).fetchone()
            if row is None or (student and row["hidden"]):
                raise NotFound("Report unavailable.")
            if op == "hide" and user["role"] == "moderator":
                db.execute("UPDATE reports SET hidden = NOT hidden WHERE id = %s", (key,))
            elif op == "urgent" and user["role"] == "administrator":
                db.execute("UPDATE reports SET urgent = NOT urgent WHERE id = %s", (key,))
            elif op == "advance" and user["role"] == "administrator":
                if "expected" in data and data["expected"] != row["state"]:
                    raise Conflict("The report status has changed. Reload and try again.")
                pos = STATES.index(row["state"])
                if pos == len(STATES) - 1 or row["hidden"]:
                    raise ValueError("This report cannot advance.")
                db.execute("UPDATE reports SET state = %s WHERE id = %s", (STATES[pos + 1], key))
                db.execute("INSERT INTO status_events (report_id, actor_id, old_state, new_state) "
                           "VALUES (%s, %s, %s, %s)", (key, user["id"], row["state"], STATES[pos + 1]))
            elif op == "vote" and student:
                if data.get("enabled") is True:
                    db.execute("INSERT INTO votes VALUES (%s, %s) ON CONFLICT DO NOTHING",
                               (user["id"], key))
                elif data.get("enabled") is False:
                    db.execute("DELETE FROM votes WHERE user_id = %s AND report_id = %s",
                               (user["id"], key))
                else:
                    raise ValueError("Select a vote state.")
            elif op == "comment" and student:
                db.execute("INSERT INTO comments (report_id, author_id, body) VALUES (%s, %s, %s)",
                           (key, user["id"], field(data, "comment", 300)))
            else:
                raise PermissionError("Action unavailable for your role.")
            return self.load(db, user, key)[0]
