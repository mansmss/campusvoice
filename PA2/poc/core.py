"""Framework-independent functions intended for the Django service layer."""
import re
import unicodedata
from csv import DictReader
from pathlib import Path

BASE = Path(__file__).parent
CATEGORIES = {"Connectivity": 3, "Equipment": 2, "Facilities": 2, "Schedule": 3, "Study spaces": 1}
STATES = ["Submitted", "Under Review", "In Progress", "Resolved"]
WEIGHTS = {"title": 0.65, "category": 0.20, "location": 0.15}
CUTOFF = 0.35
LIMIT = 3
STOP = set("a the an on in at by to for from of has is are and with".split())


def rows(name):
    with (BASE / name).open(encoding="utf-8", newline="") as stream:
        return list(DictReader(stream))


def normalized(text):
    """Case-fold, unify Wi-Fi spellings (wi-fi, wi fi) and drop punctuation."""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"\bwi[\s\-\u2010-\u2015]?fi\b", "wifi", text)
    return " ".join(re.findall(r"[^\W_]+", text))


def tokens(value):
    return set(normalized(value).split()) - STOP


def rank(query, records, method="weighted"):
    if method not in ("exact", "lexical", "weighted"):
        raise ValueError("Unknown method")
    source = tokens(query["title"])
    matches = []
    for row in records:
        if row.get("hidden") or row.get("state") == "Resolved":
            continue
        target = tokens(row["title"])
        if not source & target:
            continue
        score = len(source & target) / len(source | target)
        if method == "exact":
            if normalized(query["title"]) != normalized(row["title"]):
                continue
            score = 1
        elif method == "weighted":
            score = (WEIGHTS["title"] * score
                     + WEIGHTS["category"] * (query["category"] == row["category"])
                     + WEIGHTS["location"] * (normalized(query["location"]) == normalized(row["location"])))
            if score < CUTOFF:
                continue
        matches.append((int(row["id"]), score))
    return sorted(matches, key=lambda x: (-x[1], x[0]))[:LIMIT]


def breakdown(votes, days, category, urgent):
    """Return the parts of the priority score so that it can be explained."""
    if votes < 0 or days < 0:
        raise ValueError("Negative count")
    if category not in CATEGORIES:
        raise ValueError("Unknown category")
    return {"votes": 2 * votes, "age": min(days, 14),
            "category": CATEGORIES[category], "urgent": 10 * int(urgent)}


def priority(votes, days, category, urgent):
    return sum(breakdown(votes, days, category, urgent).values())


def ordered(items):
    return sorted(items, key=lambda r: (-r["score"], r["id"]))
