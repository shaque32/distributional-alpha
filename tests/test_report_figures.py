"""src.evaluation.report_figures: intervals come from the stored estimate and SE with the right reference."""
import json

import pytest
from scipy import stats

from src.evaluation import report_figures as F


def test_intervals_and_verdict(tmp_path, monkeypatch):
    run = tmp_path / "experiments" / "X" / "runs" / "20260101T000000Z"
    run.mkdir(parents=True)
    m = {"experiment_id": "X", "hypothesis_id": "H-x", "confirmatory": True, "trial_number": 1, "status": "completed",
         "threshold": {"clauses": {"a": {"pass": True}, "clark_west": {"pass": False, "value": 0.4}}},
         "walk_forward": {"oos_r2": -0.1, "n_test": 10, "first_origin": "2010-01-29"},
         "coefficients": {"terms": {"b": {"methods": {
             "newey_west": {"estimate": 1.0, "se": 0.5, "reference": "standard normal", "p_one_sided": 0.02},
             "nonoverlap_january": {"estimate": 2.0, "se": 1.0, "reference": "Student t, 9 dof", "p_one_sided": 0.04}},
             "most_conservative": {"p_one_sided": 0.04}}}},
         "mde": {"detectable": False, "grid": [[0.0, 0.05], [0.3, 0.4]]}}
    (run / "metrics.json").write_text(json.dumps(m))
    monkeypatch.setattr(F, "ROOT", tmp_path)
    f = F.figures(run)
    nw = f["terms"]["b"]["methods"]["newey_west"]
    assert nw["lower"] == pytest.approx(1.0 - stats.norm.ppf(0.975) * 0.5)
    jan = f["terms"]["b"]["methods"]["nonoverlap_january"]
    assert jan["upper"] == pytest.approx(2.0 + stats.t.ppf(0.975, 9) * 1.0)
    assert f["verdict"] == "fail" and f["mde"]["max_power_on_grid"] == 0.4 and f["mde"]["largest_effect_on_grid"] == 0.3
