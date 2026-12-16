"""Risk diagnostics from stored run outputs (spec section 4.2, risk analyst inputs). No new estimation, no data access.

For each counted run: the forecast tilt d = f_unrestricted - f_restricted (what the registered term adds), its
correlation with the curve state and macro features at the same origins (slope, lagged excess return, forward
spread factor, unemployment, inflation), the mean squared-error loss differential by dated policy cycle, and the
share of the loss differential from the largest few origins. These are the inputs the risk analyst needs to ask
whether a signal is a hidden duration, carry or recession bet. Output: risk/outputs/<experiment>.json.

Usage: python -m src.risk.diagnostics [experiment ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
STATE_COLS = ["slope_2y_3m", "lag_rx12", "cp", "ur", "cpi_g12", "core_g12", "payroll_g12", "f1", "C", "K", "energy_g12",
              "gap_x_K", "med_wage_g4"]


def _latest(exp: str) -> Path | None:
    runs = sorted((ROOT / "experiments" / exp / "runs").glob("*/predictions.parquet"))
    return runs[-1].parent if runs else None


def diagnostics(run: Path, cycles: list[dict]) -> dict:
    p = pd.read_parquet(run / "predictions.parquet")
    f = pd.read_parquet(run / "features.parquet")
    p.index, f.index = pd.to_datetime(p.index), pd.to_datetime(f.index)
    p = p[p["y"].notna() & p["f_restricted"].notna() & p["f_unrestricted"].notna()]   # realized test origins only
    d = p["f_unrestricted"] - p["f_restricted"]
    e_r, e_u = p["y"] - p["f_restricted"], p["y"] - p["f_unrestricted"]
    loss_diff = e_r ** 2 - e_u ** 2           # positive where the registered term helps
    out = {"run": run.relative_to(ROOT).as_posix(), "n_test": int(len(p)),
           "tilt": {"mean": float(d.mean()), "sd": float(d.std()), "share_positive": float((d > 0).mean())},
           "corr_tilt_with_state": {}, "loss_differential_by_cycle": {}, "concentration": {}}
    common = p.index.intersection(f.index)
    for c in STATE_COLS:
        if c in f.columns:
            x = pd.to_numeric(f.loc[common, c], errors="coerce")
            ok = x.notna() & d.loc[common].notna()
            if ok.sum() > 3 and x[ok].std() > 0 and d.loc[common][ok].std() > 0:
                out["corr_tilt_with_state"][c] = float(np.corrcoef(x[ok], d.loc[common][ok])[0, 1])
    out["corr_tilt_with_realized_target"] = float(np.corrcoef(d, p["y"])[0, 1]) if d.std() > 0 else None
    for cy in cycles:
        m = (p.index >= pd.Timestamp(cy["start"])) & (p.index <= pd.Timestamp(cy["end"]))
        if m.any():
            out["loss_differential_by_cycle"][cy["name"]] = {"n": int(m.sum()), "mean": float(loss_diff[m].mean()),
                                                             "sum": float(loss_diff[m].sum())}
    tot = float(loss_diff.sum())
    order = loss_diff.abs().sort_values(ascending=False)
    out["concentration"] = {"total_loss_differential": tot,
                            "largest_3_origins": [str(i.date()) for i in order.index[:3]],
                            "largest_3_sum": float(loss_diff.loc[order.index[:3]].sum())}
    return out


def main(argv: list[str] | None = None) -> int:
    cycles = yaml.safe_load((ROOT / "governance" / "policy_cycles.yaml").read_text())["cycles"]
    exps = argv or sorted(q.name for q in (ROOT / "experiments").iterdir() if q.is_dir())
    outdir = ROOT / "risk" / "outputs"
    outdir.mkdir(parents=True, exist_ok=True)
    for e in exps:
        run = _latest(e)
        if run is None:
            continue
        res = diagnostics(run, cycles)
        (outdir / f"{e}.json").write_text(json.dumps(res, indent=2, default=str))
        print(json.dumps({"experiment": e, "risk_outputs": f"risk/outputs/{e}.json"}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
