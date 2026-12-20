"""Exact matching for the old IMF high/low split. Input CSV: iso,group,X (group in {high,low}; X in pp or blank).
Rule: both X>0, |X_h - X_l| <= tol; maximise pairs without replacement, then minimise total |dX|, ties by ISO code.
Brute force over assignments is fine for <= 16 countries per origin."""
import csv, itertools, sys

def match(rows, tol=1.0):
    hi = sorted([r for r in rows if r["group"] == "high" and r["X"] is not None and r["X"] > 0], key=lambda r: r["iso"])
    lo = sorted([r for r in rows if r["group"] == "low" and r["X"] is not None and r["X"] > 0], key=lambda r: r["iso"])
    edges = {(h["iso"], l["iso"]): abs(h["X"] - l["X"]) for h in hi for l in lo if abs(h["X"] - l["X"]) <= tol + 1e-12}
    best = (0, 0.0, ())
    his = [h["iso"] for h in hi]
    def rec(i, used, pairs, dist):
        nonlocal best
        if i == len(his):
            key = (len(pairs), -dist, tuple(sorted(pairs)))
            cur = (best[0], -best[1], best[2])
            if (key[0], key[1]) > (cur[0], cur[1]) or ((key[0], key[1]) == (cur[0], cur[1]) and key[2] < cur[2]):
                best = (len(pairs), dist, tuple(sorted(pairs)))
            return
        rec(i + 1, used, pairs, dist)
        for (h, l), d in edges.items():
            if h == his[i] and l not in used:
                rec(i + 1, used | {l}, pairs + [(h, l)], dist + d)
    rec(0, frozenset(), [], 0.0)
    return best

if __name__ == "__main__":
    rows = []
    for r in csv.DictReader(open(sys.argv[1])):
        r["X"] = float(r["X"]) if r["X"] not in ("", None) else None
        rows.append(r)
    n, d, pairs = match(rows)
    print(f"pairs={n} total_abs_distance={d:.2f}")
    for p in pairs: print(*p)
