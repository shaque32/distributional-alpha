"""Synthetic-only power check for MT1. Reads no real data. See PREREG.md."""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from mt1 import build, run, verdict

IDX = pd.period_range("1992-01", "2023-12", freq="M")
SEAS = np.array([0.5, -0.1, -0.2, -0.4, 0.1, 0.4, 0.1, -0.2, -0.3, -0.1, 0.0, -0.2])


def synth(rng: np.random.Generator, rho: float):
    n = len(IDX)
    month = IDX.month.to_numpy() - 1
    rel = {k: rng.normal(0, 0.45, n) for k in ("g1", "g2", "pl")}  # group-minus-headline monthly change, noisy
    s1 = np.convolve(rel["g1"], np.ones(3) / 3, mode="full")[:n]  # trailing 3-month mean
    beta = rho / np.sqrt(1 - rho ** 2) * 0.15 / s1.std()
    du = np.zeros(n)
    for t in range(1, n):
        du[t] = SEAS[month[t]] + 0.1 * du[t - 1] + beta * s1[t - 1] + rng.normal(0, 0.15)
    u = 5.5 + np.cumsum(du)
    out = {"u": pd.Series(u, IDX)}
    for k in rel:
        out[k] = pd.Series(8.0 + np.cumsum(du + rel[k]), IDX)
    return out


def main(reps: int = 400) -> int:
    rng = np.random.default_rng(20261217)
    table = {}
    n_oos = None
    for rho in (0.0, 0.15, 0.20, 0.25, 0.30):
        counts = {"PASS": 0, "CLEAR FAIL": 0, "INCONCLUSIVE": 0}
        for _ in range(reps):
            d = synth(rng, rho)
            res = [run(build(d["u"], d[k])) for k in ("g1", "g2")]
            pl = run(build(d["u"], d["pl"]))
            n_oos = res[0]["n_oos"]
            counts[verdict(res, pl)] += 1
        table[str(rho)] = {k: v / reps for k, v in counts.items()}
    gate = {
        "false_pass_at_0": table["0.0"]["PASS"] <= 0.005,
        "clear_fail_at_0": table["0.0"]["CLEAR FAIL"] >= 0.80,
        "pass_at_0.30": table["0.3"]["PASS"] >= 0.80,
    }
    out = {"reps": reps, "n_oos": n_oos, "seed": 20261217, "table": table, "gate": gate,
           "gate_passed": all(gate.values())}
    json.dump(out, open("power_check.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    return 0 if out["gate_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
