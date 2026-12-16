"""Compare this replication's metrics.json with another run's metrics file and report deltas.

Usage:  python3 -I compare.py <reference_metrics.json> [--out deltas.json]

The comparison is done here in code. Both files are flattened to dotted keys; numeric leaves are
matched on identical dotted keys first, then on the aliases below (first alias found in the
reference wins). Delta = reference - this replication.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEADLINE = {
    "n_decision_dates": ["n_decision_dates", "n_obs", "n"],
    "first_decision_date": ["first_decision_date"],
    "first_oos_origin": ["first_oos_origin"],
    "n_oos": ["n_oos"],
    "oos_r2": ["oos_r2", "oos_r_squared"],
    "clark_west_stat": ["clark_west_stat", "cw_stat"],
    "clark_west_p": ["clark_west_p", "cw_p"],
    "coef_q.newey_west.b_q": ["coef_q.newey_west.b_q", "b_q", "coef_q", "beta_q"],
    "coef_q.newey_west.se_q": ["coef_q.newey_west.se_q", "se_q_nw", "se_q"],
    "coef_q.hodrick_1b.se_q": ["coef_q.hodrick_1b.se_q", "se_q_hodrick"],
    "coef_q.non_overlapping_january.b_q": ["coef_q.non_overlapping_january.b_q"],
    "coef_q.non_overlapping_january.se_q": ["coef_q.non_overlapping_january.se_q"],
    "coef_qK.newey_west.b_qK": ["coef_qK.newey_west.b_qK", "b_qK", "coef_qK", "beta_qK"],
    "coef_qK.newey_west.se_qK": ["coef_qK.newey_west.se_qK", "se_qK_nw", "se_qK"],
    "coef_qK.hodrick_1b.se_qK": ["coef_qK.hodrick_1b.se_qK", "se_qK_hodrick"],
    "most_conservative_p.q_gt_0": ["most_conservative_p.q_gt_0"],
    "most_conservative_p.q_plus_qK_le_0__p_for_sum_lt_0": ["most_conservative_p.q_plus_qK_le_0__p_for_sum_lt_0"],
}


def flatten(o, prefix=""):
    out = {}
    if isinstance(o, dict):
        for k, v in o.items():
            out.update(flatten(v, prefix + str(k) + "."))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            out.update(flatten(v, prefix + str(i) + "."))
    else:
        out[prefix[:-1]] = o
    return out


def lookup(flat, alias):
    if alias in flat:
        return alias, flat[alias]
    hits = [k for k in flat if k.endswith("." + alias)]
    if len(hits) == 1:
        return hits[0], flat[hits[0]]
    return None, None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ref = flatten(json.load(open(sys.argv[1])))
    mine = flatten(json.load(open(HERE / "metrics.json")))
    rows = []
    for key, aliases in HEADLINE.items():
        mv = mine.get(key)
        rk = rv = None
        for a in aliases:
            rk, rv = lookup(ref, a)
            if rk is not None:
                break
        row = {"metric": key, "replication": mv, "reference_key": rk, "reference": rv}
        if isinstance(mv, (int, float)) and isinstance(rv, (int, float)) and not isinstance(mv, bool):
            row["delta_reference_minus_replication"] = rv - mv
        elif rk is not None:
            row["equal"] = mv == rv
        rows.append(row)
    out = {"reference_file": sys.argv[1], "headline": rows}
    target = HERE / "deltas.json"
    if "--out" in sys.argv:
        target = Path(sys.argv[sys.argv.index("--out") + 1])
    json.dump(out, open(target, "w"), indent=1)
    for r in rows:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
