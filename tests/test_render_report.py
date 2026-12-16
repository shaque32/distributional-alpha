"""src.evaluation.render_report resolves every placeholder or fails."""
import json

import pytest

from src.evaluation import render_report as RR


def test_render_resolves_and_fails_closed(tmp_path):
    (tmp_path / "governance").mkdir()
    (tmp_path / "governance" / "state.json").write_text(json.dumps({"trial_count": 4}))
    (tmp_path / "r.json").write_text(json.dumps({"a": {"b": -0.05917, "n": 39, "d": "2013-04-30T00:00:00"}}))
    out = RR.render("x {{run:r.json#a.b}} y {{run:r.json#a.n}} z {{lab:trial_count}} d {{run:r.json#a.d}}", tmp_path)
    assert out == "x -0.059 y 39 z 4 d 2013-04-30"
    with pytest.raises(RR.RenderError):
        RR.render("{{run:r.json#a.missing}}", tmp_path)
    with pytest.raises(RR.RenderError):
        RR.render("{{run:../outside.json#a}}", tmp_path)
