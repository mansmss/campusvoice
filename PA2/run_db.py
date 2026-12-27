"""CampusVoice with accounts and PostgreSQL. Usage:
   python3 run_db.py                               start on http://127.0.0.1:8000
   python3 run_db.py role <username> <role>        student, moderator or administrator
Set DATABASE_URL to override postgresql:///campusvoice."""
import json
import os
import sys
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import psycopg

from poc.demo import Conflict, NotFound
from poc.pgstore import Store

ROOT = Path(__file__).parent / "poc"
ASSETS = {"/app.js": ("web/app.js", "text/javascript"), "/style.css": ("web/style.css", "text/css"),
          "/auth.js": ("auth/auth.js", "text/javascript")}
# Position of each role in the persona list of the existing interface.
VIEW = {"student": 0, "moderator": 2, "administrator": 3}


def page(user):
    """Reuse the existing interface: fix its view to the role and add a logout button."""
    html = (ROOT / "web/index.html").read_text(encoding="utf-8")
    bar = (f'<span class="persona" style="color:inherit">{user["username"]} ({user["role"]}) '
           '<button id="logout" type="button">Log out</button></span>')
    html = html.replace('<label class="persona">', bar + '<label class="persona" style="display:none">')
    return html.replace('<script src="/app.js"></script>',
                        f'<script src="/auth.js" data-view="{VIEW[user["role"]]}"></script>'
                        '<script src="/app.js"></script>')


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def send(self, status, content, kind="application/json", cookie=None):
        raw = content.encode() if isinstance(content, str) else (
            content if isinstance(content, bytes) else json.dumps(content).encode())
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        if cookie is not None:
            age = 86400 if cookie else 0
            self.send_header("Set-Cookie",
                             f"session={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age={age}")
        self.end_headers()
        self.wfile.write(raw)

    def token(self):
        try:
            item = SimpleCookie(self.headers.get("Cookie", "")).get("session")
        except CookieError:
            return ""
        return item.value if item else ""

    def do_GET(self):
        if self.path in ASSETS:
            file, kind = ASSETS[self.path]
            return self.send(200, (ROOT / file).read_bytes(), kind)
        if self.path != "/":
            return self.send(404, {})
        user = self.server.store.user(self.token())
        html = page(user) if user else (ROOT / "auth/login.html").read_text(encoding="utf-8")
        self.send(200, html, "text/html")

    def do_POST(self):
        # A JSON content type cannot be sent cross-site without a CORS preflight.
        if self.headers.get_content_type() != "application/json":
            return self.send(400, {"error": "Expected JSON."})
        store = self.server.store
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 1 <= size <= 16384:
                raise ValueError("Invalid request size.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Expected an object.")
            if self.path in ("/register", "/login"):
                action = store.register if self.path == "/register" else store.login
                return self.send(200, {"ok": True}, cookie=action(data))
            if self.path == "/logout":
                store.logout(self.token())
                return self.send(200, {"ok": True}, cookie="")
            if self.path != "/demo":
                return self.send(404, {})
            user = store.user(self.token())
            if not user:
                return self.send(401, {"error": "Please log in."})
            self.send(200, store.act(user, data))
        except PermissionError as exc:
            self.send(403, {"error": str(exc)})
        except NotFound as exc:
            self.send(404, {"error": str(exc)})
        except Conflict as exc:
            self.send(409, {"error": str(exc)})
        except (ValueError, TypeError) as exc:
            self.send(400, {"error": str(exc)})
        except psycopg.DataError:
            # For example a NUL character, which PostgreSQL cannot store in text.
            self.send(400, {"error": "Invalid characters in input."})
        except psycopg.OperationalError:
            self.send(503, {"error": "Database is unavailable."})


def server(url, port=8000):
    store = Store(url)
    store.init()
    http = HTTPServer(("127.0.0.1", port), Handler)
    http.store = store
    return http


if __name__ == "__main__":
    url = os.environ.get("DATABASE_URL", "postgresql:///campusvoice")
    if sys.argv[1:2] == ["role"] and len(sys.argv) == 4:
        try:
            Store(url).set_role(sys.argv[2], sys.argv[3])
        except ValueError as exc:
            sys.exit(str(exc))
        print("Role updated.")
    else:
        with server(url) as http:
            print("CampusVoice http://127.0.0.1:8000   Ctrl+C to stop", flush=True)
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                pass
