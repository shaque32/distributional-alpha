"""Runs the full pipeline on the SYNTHETIC fixture. Not evidence, not scored, no real data touched."""
from __future__ import annotations
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import synth, pipeline, params
from guard import LabelStore, spec_sha256
from stats import clustered_t, block_bootstrap


def main(planted=True, seed=11):
    cal = synth.make_calendar()
    survey = synth.make_survey(seed=1, missing_ref=("2016-05",), missing_lh=("2017-02",))
    events = synth.make_events(seed=2, cal=cal)
    prep = pipeline.prepare(survey, events, cal)
    labels = synth.make_labels(prep["rows"], planted=planted, seed=seed)
    store = LabelStore.from_synthetic(labels, prep["seal"])
    out = pipeline.evaluate(prep, store)
    print("=" * 78)
    print(f"SYNTHETIC RUN (planted_signal={planted}): code check only, NOT evidence, NO real data, NO scoring")
    print("SPEC SHA-256:", spec_sha256())
    print("=" * 78)
    print("\nEVENT FUNNEL (SYNTHETIC)")
    for name, n, removed in prep["funnel"]:
        print(f"  {name:<45s} remaining={n:5d}  removed_at_step={removed:4d}")
    print("  exclusion reasons:", prep["tbl"]["status"].value_counts().to_dict())
    print("  seal:", prep["seal"].counts(), "boundary", prep["seal"].boundary, "sealed months", prep["seal"].sealed_months)
    wf, sig = out["wf"], out["signals"]
    print(f"\nFORECASTS: {int(wf.have_forecast.sum())} of {len(wf)} dev rows have a forecast (rest: cash, <{params.MIN_TRAIN_MONTHS} training months)")
    a = out["attribution"]
    print("\nB vs C DECISIONS (SYNTHETIC)")
    print(f"  buy signals: B={int(sig.buy_B.sum())} C={int(sig.buy_C.sum())} B-lowrisk={int(sig.buy_Blow.sum())}")
    print(f"  signal decisions that differ (B vs C): {a['signal_decisions_differ']} of {a['signal_decisions_total']}")
    print(f"  filled decisions that differ: {a['filled_decisions_differ']}")
    print("\nLEDGERS (SYNTHETIC dollars)")
    for tag, r in out["ledgers"].items():
        print(f"  {tag:5s} trades={len(r.trades):4d} final_equity={r.final_equity:10.2f} worst(exposure+losses)={r.max_exposure_plus_losses:7.2f}")
    print("  combined B+C cap respected:", out["combined_cap_ok"])
    print("\nATTRIBUTION C - B (SYNTHETIC dollars)")
    for k, v in a.items():
        print(f"  {k:28s} {v:.4f}" if isinstance(v, float) else f"  {k:28s} {v}")
    # per-event net return differences (dev rows with forecasts), labels via the sealed store
    dev = prep["dev"].merge(sig[["event_id", "buy_B", "buy_C"]], on="event_id")
    y = pd.Series(store.y(dev.event_id), index=dev.event_id.values)
    d = pd.DataFrame({"event_id": dev.event_id,
                      "value": (dev.buy_C.astype(float) - dev.buy_B.astype(float)).to_numpy() * (y.to_numpy() - dev.rt_cost.to_numpy()),
                      "cluster": dev.release_month})
    print("\nSTATS on per-event net return difference C - B (SYNTHETIC; threshold 2.58 per trials.csv)")
    print("  clustered:", {k: (round(float(v), 5) if isinstance(v, (float, np.floating)) else v) for k, v in clustered_t(d, prep["seal"]).items()})
    bb = block_bootstrap(d, prep["seal"], n_boot=1000, seed=0)
    print("  block bootstrap by survey month:", {k: (np.round(v, 5).tolist() if k == "ci95" else v) for k, v in bb.items()})
    m = wf.have_forecast.to_numpy()
    yy = y.reindex(wf.event_id).to_numpy()
    for c in ("predB", "predC", "predD"):
        print(f"  OOS MSE {c}: {np.mean((yy[m] - wf[c].to_numpy()[m]) ** 2):.6f}  (diagnostic only; Diagnostic never drives decisions)")
    print("\nSealed rows were never read: LabelStore refuses them. All numbers above are from SYNTHETIC data.")


if __name__ == "__main__":
    main()
