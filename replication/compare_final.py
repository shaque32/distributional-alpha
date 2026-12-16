"""Code comparison of each final replication with the original counted run (spec section 10). Reports deltas in
coefficient, standard error and out-of-sample R-squared, plus sample and verdict. For C2 the final replicator
reported both readings of "Development sample as C1"; the reading whose first decision date matches the original's
is compared like for like, and the other is listed. Writes replication/final_<id>/delta.json.
Usage: uv run python replication/compare_final.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {"H-rates_front_end-01": "experiments/C1/runs/20261216T033935Z",
        "H-fiscal_inflation-02": "experiments/C2/runs/20261216T034055Z"}


def dig(d, path, default=None):
    for k in path.split("."):
        if isinstance(d, dict) and k in d:
            d = d[k]
        else:
            return default
    return d


def original(hyp: str) -> dict:
    m = json.loads((ROOT / RUNS[hyp] / "metrics.json").read_text())
    term = "W_1mC" if hyp.startswith("H-rates") else "q_CE"
    nw = dig(m, f"coefficients.terms.{term}.methods.newey_west", {})
    clauses = dig(m, "threshold.clauses", {})
    return {"first_decision_date": str(dig(m, "design.first_decision_date"))[:10],
            "n_realized_origins": dig(m, "effective_sample.n_realized_origins"),
            "first_oos_origin": str(dig(m, "walk_forward.first_origin"))[:10], "n_oos": dig(m, "walk_forward.n_test"),
            "oos_r2": dig(m, "walk_forward.oos_r2"), "clark_west_p": dig(clauses, "clark_west.value"),
            "b": nw.get("estimate"), "se_b_newey_west": nw.get("se"),
            "verdict": "pass" if clauses and all(v.get("pass") is True for v in clauses.values()) else "fail"}


def final_c1(m: dict) -> dict:
    return {"first_decision_date": m.get("first_decision_date"), "n_realized_origins": m.get("n_decision_dates"),
            "first_oos_origin": m.get("first_oos_origin"), "n_oos": m.get("n_oos"), "oos_r2": m.get("oos_r2"),
            "clark_west_p": m.get("clark_west_p"), "b": m.get("b_hat"), "se_b_newey_west": m.get("se_b_newey_west"),
            "verdict": str(dig(m, "threshold_verdict.verdict", m.get("threshold_verdict"))).lower()}


def final_c2(m: dict) -> dict:
    return {"first_decision_date": m.get("first_decision_date"), "n_realized_origins": m.get("n_decision_dates"),
            "first_oos_origin": m.get("first_oos_origin"), "n_oos": m.get("n_oos"), "oos_r2": m.get("oos_r2"),
            "clark_west_p": m.get("clark_west_p"),
            "b": dig(m, "coef_q.newey_west.b_q", dig(m, "inference.newey_west.b_q")),
            "se_b_newey_west": dig(m, "coef_q.newey_west.se_q", dig(m, "inference.newey_west.se_q")),
            "verdict": str(dig(m, "threshold_verdict.verdict")).lower()}


def delta(o: dict, f: dict) -> dict:
    out = {}
    for k in o:
        row = {"original": o[k], "final": f.get(k)}
        if isinstance(o[k], (int, float)) and isinstance(f.get(k), (int, float)):
            row["delta"] = f[k] - o[k]
            if k in ("oos_r2", "b"):
                row["same_sign"] = (f[k] > 0) == (o[k] > 0)
        out[k] = row
    return out


def main() -> int:
    for hyp in RUNS:
        fdir = ROOT / "replication" / f"final_{hyp}"
        fm = json.loads((fdir / "metrics.json").read_text())
        o = original(hyp)
        res = {"hypothesis_id": hyp, "original_run": RUNS[hyp], "final": fdir.relative_to(ROOT).as_posix()}
        if hyp.startswith("H-rates"):
            res["headline"] = delta(o, final_c1(fm))
        else:
            res["headline"] = delta(o, final_c2(fm))
            b = fm.get("sensitivity_sample_reading_B") or {}
            fb = final_c2(b)
            res["alternative_reading"] = delta(o, fb)
            res["like_for_like"] = ("alternative_reading" if fb.get("first_decision_date") == o["first_decision_date"]
                                    else "headline" if fm.get("first_decision_date") == o["first_decision_date"] else None)
        res["verdicts_agree"] = all(r.get("final") == "fail" for k, r in
                                    [("h", res["headline"]["verdict"])] + ([("a", res["alternative_reading"]["verdict"])]
                                                                           if "alternative_reading" in res else [])) \
            and res["headline"]["verdict"]["original"] == "fail"
        (fdir / "delta.json").write_text(json.dumps(res, indent=2, default=str))
        print(json.dumps({"hypothesis": hyp, "verdicts_agree": res["verdicts_agree"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
