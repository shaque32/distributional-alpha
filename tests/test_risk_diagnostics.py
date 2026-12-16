"""src.risk.diagnostics uses realized test origins only and signs the loss differential so positive means the term helps."""
import numpy as np
import pandas as pd

from src.risk import diagnostics as D


def test_diagnostics_signs_and_filters(tmp_path, monkeypatch):
    run = tmp_path / "experiments" / "X" / "runs" / "r"
    run.mkdir(parents=True)
    idx = pd.to_datetime(["2010-01-29", "2010-04-30", "2010-07-30", "2010-10-29", "2011-01-31"])
    p = pd.DataFrame({"y": [1.0, 2.0, 0.0, -1.0, np.nan], "f_restricted": [0.0] * 5,
                      "f_unrestricted": [1.0, 2.0, 0.0, -1.0, 5.0]}, index=idx)
    f = pd.DataFrame({"slope_2y_3m": [1.0, 2.0, 0.0, -1.0, 9.0]}, index=idx)
    p.to_parquet(run / "predictions.parquet")
    f.to_parquet(run / "features.parquet")
    monkeypatch.setattr(D, "ROOT", tmp_path)
    r = D.diagnostics(run, [{"name": "c", "start": "2010-01-01", "end": "2010-12-31"}])
    assert r["n_test"] == 4
    assert r["concentration"]["total_loss_differential"] == 6.0     # perfect forecasts help: 1 + 4 + 0 + 1
    assert r["corr_tilt_with_state"]["slope_2y_3m"] == 1.0
