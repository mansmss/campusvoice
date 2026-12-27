"""Ephemeral demo state. Demo personas are selectable, not authenticated accounts."""
from datetime import datetime, timezone

from .core import CATEGORIES, STATES, rows, breakdown, rank, ordered, tokens

PEOPLE = ["Student A", "Student B", "Moderator", "Administrator"]


class NotFound(ValueError):
    """Missing or hidden report."""


class Conflict(Exception):
    """The report changed after the caller last read it."""


def flag(data, name):
    v = data.get(name, False)
    if not isinstance(v, bool):
        raise ValueError(f"{name} must be true or false.")
    return v


def field(data, name, limit):
    v = data.get(name)
    if not isinstance(v, str) or not 1 <= len(v.strip()) <= limit:
        raise ValueError(f"Enter {name} (1–{limit} characters).")
    return v.strip()


class Demo:
    def __init__(self):
        self.items = {}
        for i, r in enumerate(rows("cases.csv"), 1):
            r.update(id=i, owner="Student B", masked=i%2 == 0, hidden=False,
                     voters={f"Demo {j}" for j in range((i*7)%19)}, days=(i*3)%11,
                     urgent=False, comments=[], history=[], state=STATES[(i-1)%3])
            self.items[i] = r

    def public(self, row, actor):
        out = {k:row[k] for k in ("id","title","details","location","category","state",
                                    "days","urgent","hidden","comments")}
        out.update(author="Anonymous" if row["masked"] and actor in PEOPLE[:2] else row["owner"],
                   votes=len(row["voters"]), voted=actor in row["voters"])
        out["breakdown"] = breakdown(out["votes"], row["days"], row["category"], row["urgent"])
        out["score"] = sum(out["breakdown"].values())
        out["history"] = [dict(event) for event in row["history"]]
        return out

    def act(self, data):
        actor, op = data.get("actor"), data.get("op")
        if actor not in PEOPLE:
            raise PermissionError("Choose a demo persona.")
        student = actor in PEOPLE[:2]
        if op == "feed":
            return ordered([self.public(r, actor) for r in self.items.values()
                            if not r["hidden"] or not student])
        if op in ("create", "match"):
            if not student:
                raise PermissionError("Only students submit reports.")
            cat = data.get("category")
            if cat not in CATEGORIES:
                raise ValueError("Choose a category.")
            query = dict(title=field(data, "title", 120), location=field(data, "location", 80),
                         category=cat)
            if op == "match":
                words = tokens(query["title"])
                return [dict(self.public(self.items[i], actor), match=round(score*100),
                             shared=sorted(words & tokens(self.items[i]["title"])))
                        for i,score in rank(query, self.items.values())]
            key = len(self.items)+1
            self.items[key] = dict(query, id=key, owner=actor, details=field(data,"details",1000),
                                   masked=flag(data, "masked"), hidden=False, voters=set(),
                                   days=0, urgent=False, comments=[], history=[], state=STATES[0])
            return self.public(self.items[key], actor)
        key = data.get("id")
        row = self.items.get(key) if type(key) is int else None
        if row is None or (student and row["hidden"]):
            raise NotFound("Report unavailable.")
        if op == "hide" and actor == "Moderator":
            row["hidden"] = not row["hidden"]
        elif op == "advance" and actor == "Administrator":
            # Optional optimistic check: reject a transition based on stale data.
            if "expected" in data and data["expected"] != row["state"]:
                raise Conflict("The report status has changed. Reload and try again.")
            pos = STATES.index(row["state"])
            if pos == 3 or row["hidden"]:
                raise ValueError("This report cannot advance.")
            row["state"] = STATES[pos+1]
            row["history"].append({"from": STATES[pos], "to": row["state"], "by": actor,
                                   "at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        elif op == "urgent" and actor == "Administrator":
            row["urgent"] = not row["urgent"]
        elif op == "vote" and student:
            if data.get("enabled") is True:
                row["voters"].add(actor)
            elif data.get("enabled") is False:
                row["voters"].discard(actor)
            else:
                raise ValueError("Select a vote state.")
        elif op == "comment" and student:
            row["comments"].append(field(data,"comment",300))
        else:
            raise PermissionError("Action unavailable for this persona.")
        return self.public(row, actor)
