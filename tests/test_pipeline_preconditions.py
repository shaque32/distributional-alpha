"""Card preconditions are enforced for confirmatory runs (audit/wave4_pipeline.md finding 2) and the readings the
auditor listed as unrecorded are recorded (finding 7). SYNTHETIC fixtures only; every root is a pytest temporary
directory, and the trial counter is never touched (src.conductor.common state functions are replaced by spies)."""
import hashlib
import json
import shutil
import types

import numpy as np
import pandas as pd
import pytest
import yaml

from src import run as R
from src.ingestion import common as C
from tests.test_pipeline_synthetic import REPO, synthetic_world  # noqa: F401

CARDS = {"C1": "H-rates_front_end-01", "C2": "H-fiscal_inflation-02"}


def _cfg(name, n_sims=50, **changes):
    c = yaml.safe_load((REPO / "experiments" / name / "config.yaml").read_text())
    c["mde"]["n_sims"] = n_sims
    c.update(changes)
    return c


def _sub_root(root, dst, first_print_status=None):
    """Copy of the synthetic root's governance inputs, cards, registry and ingest reports (not raw data)."""
    for rel in ("hypotheses", "governance"):
        shutil.copytree(root / rel, dst / rel)
    shutil.copytree(root / "data" / "store" / "reports", dst / "data" / "store" / "reports")
    if first_print_status is not None:
        p = dst / "data" / "store" / "reports" / "BLS_CPS_WEEKLY_EARNINGS_DECILES" / "ingest_report.json"
        rep = json.loads(p.read_text())
        rep["first_print_check"]["status"] = first_print_status
        p.write_text(json.dumps(rep))
    return dst


def _sha(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------------------------------------------
# rules
# ---------------------------------------------------------------------------------------------------------------
def test_card_precondition_rules():
    card = {"preconditions": ["A text", "B text"]}
    cmap = [{"card_index": 0, "text_sha256": _sha("A text"), "checks": ["a"]},
            {"card_index": 1, "text_sha256": _sha("B text"), "checks": ["b"], "on_fail": "downgrade"}]
    cfg = {"preconditions": {"card_map": cmap}}

    def decide(checks, confirmatory=True, c=cfg):
        cards = R.card_precondition_status(c, card, checks)
        return [x["status"] for x in cards], R._precondition_decision(c, cards, confirmatory)[0]
    assert decide({"a": {"status": "pass"}, "b": {"status": "pass"}}) == (["pass", "pass"], None)
    assert decide({"a": {"status": "unverified"}, "b": {"status": "pass"}}) == (["unverified", "pass"],
                                                                                "precondition_not_met")
    assert decide({"a": {"status": "fail"}, "b": {"status": "pass"}})[1] == "precondition_not_met"
    assert decide({"a": {"status": "pass"}, "b": {"status": "fail_downgrade"}})[1] == "downgraded_exploratory"
    assert decide({"a": {"status": "pass"}})[0] == ["pass", "unverified"]                  # check never ran
    assert decide({"a": {"status": "pass"}, "b": {"status": "pending"}}) == (["pass", "pending"], None)
    # exploratory: recorded, not enforced (unless the config asks to refuse)
    assert decide({"a": {"status": "unverified"}, "b": {"status": "fail_downgrade"}}, confirmatory=False)[1] is None
    refuse = {"preconditions": {"card_map": cmap, "on_unverified": "refuse"}}
    assert decide({"a": {"status": "unverified"}, "b": {"status": "pass"}}, False, refuse)[1] == "precondition_not_met"
    # an unmapped card precondition, or a mapping whose text hash does not match the card, is unverified
    assert decide({"a": {"status": "pass"}}, c={"preconditions": {"card_map": cmap[:1]}}) == (
        ["pass", "unverified"], "precondition_not_met")
    bad = [dict(cmap[0], text_sha256="0" * 16), cmap[1]]
    assert decide({"a": {"status": "pass"}, "b": {"status": "pass"}}, c={"preconditions": {"card_map": bad}})[1] \
        == "precondition_not_met"
    with pytest.raises(ValueError):
        R.card_precondition_status({"preconditions": {"card_map": [{"card_index": 5, "checks": ["a"]}]}}, card, {})


def test_confirmatory_configs_map_every_card_precondition_and_record_interpretations():
    for name, card_id in CARDS.items():
        cfg = _cfg(name)
        card = yaml.safe_load((REPO / "hypotheses" / "frozen" / f"{card_id}.yaml").read_text())
        st = R.card_precondition_status(cfg, card, {})
        assert len(st) == len(card["preconditions"]) and all(s.get("reason") is None for s in st), \
            "every card precondition is mapped with a matching text hash"
        assert set(R.REQUIRED_INTERPRETATIONS) <= set(cfg["interpretations"])
        assert cfg["preconditions"]["on_unverified"] == "refuse"
        assert R.preflight(cfg, REPO) == [] or all("input missing" in p or "frozen mapping" in p
                                                   for p in R.preflight(cfg, REPO))
        for drop in ("interpretations", "preconditions"):
            c2 = dict(cfg)
            c2[drop] = {} if drop == "interpretations" else {"checks": cfg["preconditions"]["checks"]}
            assert any("interpretations" in p or "card_map" in p for p in R.preflight(c2, REPO))
    for name in ("C1x_h15", "C2x_residual_core"):
        cfg = _cfg(name)
        assert cfg["confirmatory"] is False and cfg["preconditions"]["on_unverified"] == "record"


def test_interpretations_are_checked_against_settings_and_count_the_c_rounding_band():
    cfg = _cfg("C1")
    feats = pd.DataFrame({"core_g12": [3.04, 3.06, 2.9, 3.0, np.nan]})
    rec = R.interpretation_record(cfg, feats)
    assert rec["facts"]["c_rule_rounding_applied"] == "one_decimal"   # director decision 7
    assert rec["facts"]["c_rule_dates_classified_differently_unrounded_vs_one_decimal"] == 1
    assert rec["facts"]["c_rule_dates_with_core_change"] == 4
    assert rec["facts"]["code_constants"]["hodrick_1b_dependent_variable"] == "r1q"
    assert rec["declared"]["c_rule_rounding"]["value"] == "one_decimal"
    wrong = _cfg("C1")
    wrong["features"]["C"]["rounding"] = "none"                 # setting no longer matches the recorded reading
    with pytest.raises(ValueError):
        R.interpretation_record(wrong, feats)
    bad = _cfg("C1")
    bad["features"]["C"]["rounding"] = "two_decimals"
    bad["interpretations"]["c_rule_rounding"]["value"] = "two_decimals"
    with pytest.raises(ValueError):
        R.interpretation_record(bad, feats)


# ---------------------------------------------------------------------------------------------------------------
# end to end on the synthetic world
# ---------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("status", ["unverified", "parser_unreliable"])
def test_confirmatory_run_with_unverified_precondition_reports_no_pass_or_fail(synthetic_world, tmp_path, status):
    root, world, tr = synthetic_world
    sub = _sub_root(root, tmp_path / "root", first_print_status=status)
    out = tmp_path / "run"
    m = R.run_experiment(_cfg("C1"), out, sub, store=C.read_store(root))
    assert m["status"] == "precondition_not_met" and m["confirmatory_status"] == "precondition_not_met"
    assert "threshold" not in m and "walk_forward" not in m and "coefficients" not in m
    pre = m["preconditions"]
    assert pre["card"][0]["status"] == "unverified" and pre["binding_all_pass"] is False
    assert pre["checks"]["decile_not_revised_or_first_prints"]["status"] == "unverified"
    assert pre["checks"]["mde_recorded_before_targets"]["status"] == "not evaluated"
    for f in ("metrics.json", "preconditions.json", "log.txt"):
        assert (out / f).exists(), f
    for f in ("mde.json", "predictions.parquet", "features.parquet"):
        assert not (out / f).exists(), f
    saved = json.loads((out / "metrics.json").read_text())
    assert saved["status"] == "precondition_not_met" and "threshold" not in saved


def test_exploratory_run_records_the_unverified_precondition_and_continues(synthetic_world, tmp_path):
    root, world, tr = synthetic_world
    sub = _sub_root(root, tmp_path / "root", first_print_status="unverified")
    cfg = _cfg("C1", confirmatory=False, experiment_id="C1_exploratory_test")
    cfg["preconditions"]["on_unverified"] = "record"
    m = R.run_experiment(cfg, tmp_path / "run", sub, store=C.read_store(root))
    assert m["status"] == "completed" and m["confirmatory_status"] == "exploratory"
    assert m["preconditions"]["card"][0]["status"] == "unverified"
    assert m["preconditions"]["card"][1]["status"] == "pass"            # MDE computed before targets
    assert m["threshold"]["clauses"]["holm"]["pass"] is None             # exploratory: never a confirmatory claim


def test_main_counts_no_trial_when_a_card_precondition_is_not_met(synthetic_world, tmp_path, monkeypatch):
    rc, calls, sub = _main(synthetic_world, tmp_path, monkeypatch, first_print_status="unverified")
    assert rc == 1
    assert [c for c in calls if c != "prepare"] == [], "the trial counter was neither read nor written"
    assert not (sub / "experiments" / "C1" / "runs").exists()
    (rec,) = list((sub / "experiments" / "C1" / "precondition_checks").glob("*/metrics.json"))
    m = json.loads(rec.read_text())
    assert m["status"] == "precondition_not_met" and m["trial_counted"] is False and m["trial_number"] is None
    assert "threshold" not in m
    assert (rec.parent / "preconditions.json").exists() and (rec.parent / "log.txt").exists()


def test_main_counts_the_trial_only_after_preconditions_pass(synthetic_world, tmp_path, monkeypatch):
    rc, calls, sub = _main(synthetic_world, tmp_path, monkeypatch)
    assert rc == 0
    assert calls[0] == "prepare" and calls[1] == "load_state" and calls[2][0] == "save_state"
    assert calls[2][1]["trial_count"] == 1 and len([c for c in calls if c[0] == "save_state"]) == 1
    (run,) = list((sub / "experiments" / "C1" / "runs").glob("*"))
    m = json.loads((run / "metrics.json").read_text())
    assert m["status"] == "completed" and m["trial_number"] == 1 and m["confirmatory_status"] == "valid"
    assert m["preconditions"]["binding_all_pass"] is True
    assert not (sub / "experiments" / "C1" / "precondition_checks").exists()
    log = (run / "log.txt").read_text()
    assert log.index("MDE computed") < log.index("MDE recorded before targets") < log.index("walk-forward")


def _main(world_fixture, tmp_path, monkeypatch, first_print_status=None):
    import src.conductor.common as cc
    root, world, tr = world_fixture
    sub = _sub_root(root, tmp_path / "root", first_print_status=first_print_status)
    cfg = _cfg("C1")
    cfg["inputs"] = []
    (sub / "experiments" / "C1").mkdir(parents=True)
    (sub / "experiments" / "C1" / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    calls: list = []
    state = {"trial_count": 0}
    monkeypatch.setattr(cc, "tree_is_dirty", lambda: False)
    monkeypatch.setattr(cc, "head_sha", lambda: "0" * 40)
    monkeypatch.setattr(cc, "load_state", lambda: calls.append("load_state") or dict(state))
    monkeypatch.setattr(cc, "save_state", lambda s: calls.append(("save_state", dict(s))))
    monkeypatch.setattr(R, "ROOT", sub)
    monkeypatch.setattr(R, "preflight", lambda c, root=None: [])
    monkeypatch.setattr(R.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=0))
    store = C.read_store(root)
    orig = R.prepare

    def prep(c, r=None, store_=None):
        calls.append("prepare")
        return orig(c, sub, store=store)
    monkeypatch.setattr(R, "prepare", prep)
    rc = R.main(["experiments/C1/config.yaml"])
    return rc, calls, sub
