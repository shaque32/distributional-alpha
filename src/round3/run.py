"""Round 3 confirmatory run of a frozen panel card (round3/SPEC_R3.md section 3, step 5).

Runs the registered threshold ONCE on real data, with the critical values recorded by the power gate for the same
design, and appends one trial to round2/trial_ledger.csv. Refuses if the card is not in the Gate 1 freeze record or
if a run directory for it already exists (no second look).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src.round3 import designs as D
from src.round3.panel_power import PanelSim

ROOT = Path(__file__).resolve().parents[2]
FREEZE = ROOT / "round3" / "decisions" / "G1_freeze.md"
LEDGER = ROOT / "round2" / "trial_ledger.csv"


class RealPanel(PanelSim):
    """PanelSim's estimators on real data: X = [const, baseline terms..., x], all demeaned across units per period."""

    def __init__(self, x: np.ndarray, base: list[np.ndarray], d, mask: np.ndarray):
        self.d = d
        self.T, self.N = x.shape
        self.L = math.ceil(1.5 * d.horizon)
        self.mask = mask
        self.reg = np.asarray(d.region)
        self.regions = sorted(set(d.region))

        def dm(a):
            a = np.where(mask, a, 0.0)
            return np.where(mask, a - a.sum(1, keepdims=True) / np.maximum(mask.sum(1, keepdims=True), 1), 0.0)
        xs = dm(x)
        sd = math.sqrt((xs[mask] ** 2).mean())
        self.x = xs / sd * d.sign
        X = np.stack([mask.astype(float)] + [dm(b) for b in base] + [self.x], axis=2)
        self.X = X * mask[..., None]
        self.k = X.shape[2]
        self.S = np.einsum("tni,tnj->tij", self.X, self.X)
        self.nt = mask.sum(1)
        self.loco_keep = [self._cycle_keep(c) for c in d.cycles]
        self.dm = dm


def laus_panel(dates: pd.DatetimeIndex, states: list[str]) -> pd.DataFrame:
    o = pd.read_parquet(ROOT / "data" / "store" / "round3" / "outcomes.parquet").drop_duplicates(["series_id", "obs_date"])
    u = D.wide(o, {s: f"LASST{s}0000000000003" for s in states})
    return u


def run_state_01() -> dict:
    d = D.load()
    v, des, prov = D.build_state_01(d)
    rec = json.loads((ROOT / "round3" / "power" / "R3-state-01" / "stage_a_v2.json").read_text())
    dates = pd.date_range(prov["origins"].split("..")[0], prov["origins"].split("..")[1], freq="MS")
    sts = sorted(D.DIVISION)
    u = laus_panel(dates, sts)[sts]
    assert u.index.max() < pd.Timestamp("2024-01-01")
    tp = D.wide(d, {s: f"SMS{s}000000500000001" for s in sts})[sts]
    y = (u.shift(-3) - u).reindex(dates).values                 # u(t+3) - u(t)
    b1 = (u - u.shift(3)).reindex(dates).values                 # lagged 3-month change
    b2 = np.log(tp).diff(3).reindex(dates).values               # total private job growth
    b3 = (u - u.shift(12)).reindex(dates).values                # lagged 12-month change
    mask = np.isfinite(v) & np.isfinite(y) & np.isfinite(b1) & np.isfinite(b2) & np.isfinite(b3)
    P = RealPanel(np.nan_to_num(v), [np.nan_to_num(b1), np.nan_to_num(b2), np.nan_to_num(b3)], des, mask)
    yy = P.dm(np.nan_to_num(y))
    crit = rec["null"]
    cw, oos = P.wf(yy)
    ok_coef, _, z = P.coef_clause(yy)
    beta, *_ = P._ols_periods(yy, np.ones(P.T, bool))
    subs = {f"{a}..{b}": float(P.sign_on(yy, P._range(i, j))) for (a, b), (i, j) in zip(prov["subperiods"], des.subperiods)}
    loco = []
    for name, kk, cl in zip(prov["cycle_names"], P.loco_keep, crit["crit_loco"]):
        c2, o2 = P.wf(yy, kk)
        loco.append({"cycle": name, "cw": c2, "crit": cl, "oos_r2": o2, "coef": float(P.sign_on(yy, kk)),
                     "ok": bool(np.isfinite(c2) and c2 > cl and o2 > 0 and P.sign_on(yy, kk) > 0)})
    loro = {f"region_{r}": float(P.sign_on(yy, None, P.reg != r)) for r in P.regions}
    clauses = {
        "wf_cw": bool(np.isfinite(cw) and cw > crit["crit"] and oos > 0),
        "coef_t3": bool(ok_coef),
        "subperiods": all(b > 0 for b in subs.values()),
        "loco": all(r["ok"] for r in loco),
        "loro": all(b > 0 for b in loro.values()),
    }
    # in-sample incremental R-squared (pooled), for the report only
    Xf = P.X[mask]
    Y = yy[mask]
    def r2(X):
        bb = np.linalg.lstsq(X, Y, rcond=None)[0]
        e = Y - X @ bb
        return 1 - e @ e / (Y @ Y)
    return {
        "card_id": "R3-state-01", "test_id": "R3-state-01:stage_a", "registered_sign": "negative",
        "coef_on_registered_sign_scale": float(beta[-1]), "coef_note": "x standardised and multiplied by the registered sign (-1): positive = registered sign",
        "coef_per_sd_raw_sign": float(beta[-1] * des.sign),
        "z_conservative": float(z), "t_promotion": des.t_promotion,
        "cw_t": float(cw), "cw_crit_size_adjusted": crit["crit"], "oos_r2_incremental": float(oos),
        "subperiod_coefs": subs, "loco": loco, "loro_coefs": loro,
        "clauses": clauses, "passes": all(clauses.values()),
        "in_sample_incremental_r2": float(r2(Xf) - r2(Xf[:, :-1])),
        "n_unit_months": int(mask.sum()), "n_periods": int((mask.sum(1) > 0).sum()),
        "equivalence_bound_incremental_population_r2": rec["equivalence_bound_incremental_population_r2"],
        "power_record": "round3/power/R3-state-01/stage_a_v2.json",
        "baseline": ["lagged 3-month unemployment change", "3-month total private job growth", "lagged 12-month unemployment change"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("card", choices=["R3-state-01"])
    a = ap.parse_args(argv)
    if not FREEZE.exists() or a.card not in FREEZE.read_text():
        raise SystemExit("refused: card not frozen at Gate 1")
    out = ROOT / "round3" / "runs" / a.card
    if out.exists():
        raise SystemExit("refused: this card has already been run once (a second look would be a new trial)")
    res = run_state_01()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    ts = pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True)
    res.update({"git_sha": sha, "timestamp": ts})
    (out / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    rows = list(csv.DictReader(open(LEDGER)))
    n = len(rows) + 1
    with open(LEDGER, "a", newline="") as f:
        csv.writer(f).writerow([n, 3, a.card, a.card, "confirmatory", True, True, sha, ts, f"round3/runs/{a.card}",
                                "Round 3 panel, Stage A"])
    print(json.dumps(res, indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
