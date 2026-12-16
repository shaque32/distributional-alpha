"""Report figures derived deterministically from stored run outputs (no data access, no new estimation).

The frozen cards ask that a fail be reported "with the interval for b and the minimum detectable effect". The counted
runs store each registered term's estimate and standard error per inference method; this module turns them into
two-sided 95 percent intervals (normal reference for Newey-West and Hodrick 1B, Student t with the stored degrees of
freedom for the non-overlapping January regression) and summarises the stored MDE record. Output:
reports/figures/<experiment>.json, which report placeholders reference.

Usage: python -m src.evaluation.report_figures [experiment ...]   (default: every experiment's latest counted run)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
LEVEL = 0.95


def _latest(exp: str) -> Path | None:
    runs = sorted((ROOT / "experiments" / exp / "runs").glob("*/metrics.json"))
    return runs[-1].parent if runs else None


def _crit(reference: str | None) -> tuple[float, str]:
    m = re.search(r"(\d+)\s*dof", reference or "")
    if m:
        dof = int(m.group(1))
        return float(stats.t.ppf(0.5 + LEVEL / 2, dof)), f"Student t, {dof} dof"
    return float(stats.norm.ppf(0.5 + LEVEL / 2)), "standard normal"


def figures(run: Path) -> dict:
    m = json.loads((run / "metrics.json").read_text())
    out = {"run": run.relative_to(ROOT).as_posix(), "experiment_id": m["experiment_id"],
           "hypothesis_id": m["hypothesis_id"], "confirmatory": m.get("confirmatory"), "trial_number": m.get("trial_number"),
           "status": m.get("status"), "level": LEVEL, "terms": {}}
    clauses = (m.get("threshold") or {}).get("clauses") or {}
    out["threshold_pass"] = {k: v.get("pass") for k, v in clauses.items()}
    out["verdict"] = "pass" if clauses and all(v.get("pass") is True for v in clauses.values()) else "fail"
    out["oos_r2"] = (m.get("walk_forward") or {}).get("oos_r2")
    out["clark_west_p"] = ((m.get("threshold") or {}).get("clauses") or {}).get("clark_west", {}).get("value")
    out["n_test"] = (m.get("walk_forward") or {}).get("n_test")
    out["first_origin"] = (m.get("walk_forward") or {}).get("first_origin")
    for term, t in ((m.get("coefficients") or {}).get("terms") or {}).items():
        rows = {}
        for meth, r in (t.get("methods") or {}).items():
            est, se = r.get("estimate"), r.get("se")
            if est is None or se is None:
                continue
            c, ref = _crit(r.get("reference"))
            rows[meth] = {"estimate": est, "se": se, "lower": est - c * se, "upper": est + c * se, "reference": ref,
                          "p_one_sided_registered_direction": r.get("p_one_sided")}
        widest = max(rows, key=lambda k: rows[k]["upper"] - rows[k]["lower"]) if rows else None
        out["terms"][term] = {"methods": rows, "widest_interval_method": widest,
                              "most_conservative_p": (t.get("most_conservative") or {}).get("p_one_sided")}
    mde = m.get("mde") or {}
    grid = mde.get("grid") or []
    out["mde"] = {"detectable": mde.get("detectable"), "power_target": mde.get("power_target_mc_adjusted"),
                  "max_power_on_grid": max((g[1] for g in grid), default=None),
                  "largest_effect_on_grid": max((g[0] for g in grid), default=None),
                  "grid_axis": (mde.get("labels") or {}).get("grid", "population R-squared of the predictor term (see "
                                                                    "labels in metrics.json mde)")}
    eff = m.get("effective_sample") or {}
    out["effective_sample"] = {k: eff.get(k) for k in ("n_realized_origins", "n_nonoverlapping", "n_nonoverlapping_regime0",
                                                       "n_regime0_origins", "n_policy_cycles_covered")}
    return out


def main(argv: list[str] | None = None) -> int:
    exps = (argv if argv else sorted(p.name for p in (ROOT / "experiments").iterdir() if p.is_dir()))
    (ROOT / "reports" / "figures").mkdir(parents=True, exist_ok=True)
    for e in exps:
        run = _latest(e)
        if run is None:
            continue
        f = figures(run)
        p = ROOT / "reports" / "figures" / f"{e}.json"
        p.write_text(json.dumps(f, indent=2, default=str))
        print(json.dumps({"experiment": e, "figures": p.relative_to(ROOT).as_posix(), "verdict": f["verdict"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
