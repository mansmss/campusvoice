import hashlib
import platform
from .core import BASE, rows, rank


def run():
    print("Python", platform.python_version(), platform.system(), platform.machine())
    for name in ("cases.csv", "queries.csv"):
        print(name, hashlib.sha256((BASE / name).read_bytes()).hexdigest())
    pool, queries = rows("cases.csv"), rows("queries.csv")
    print("Candidates:", len(pool), "Queries:", len(queries))
    for method in ("exact", "lexical", "weighted"):
        first = hits = 0
        print("\nMethod", method)
        for q in queries:
            target = int(q["target"])
            ids = [i for i, _ in rank(q, pool, method)]
            print(f"target {target:02d}   ranked {ids}   {'hit' if target in ids else 'miss'}")
            hits += target in ids
            first += ids[:1] == [target]
        print(f"Top 1: {first}/{len(queries)}   Top 3: {hits}/{len(queries)} ({hits/len(queries):.1%})")
    return hits / len(queries) >= 0.70


if __name__ == "__main__":
    raise SystemExit(0 if run() else 1)
