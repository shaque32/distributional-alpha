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
from src.ingestion import bls_cps_earnings as E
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


def _cards_root(tmp_path):
    """A root with the frozen cards and mappings only (no data): preflight's config checks without the live store or
    ingest report (audit wave4_live_ingestion finding 9)."""
    shutil.copytree(REPO / "hypotheses", tmp_path / "hypotheses")
    return tmp_path


def test_confirmatory_configs_map_every_card_precondition_and_record_interpretations(tmp_path):
    root = _cards_root(tmp_path)
    for name, card_id in CARDS.items():
        cfg = _cfg(name)
        card = yaml.safe_load((REPO / "hypotheses" / "frozen" / f"{card_id}.yaml").read_text())
        st = R.card_precondition_status(cfg, card, {})
        assert len(st) == len(card["preconditions"]) and all(s.get("reason") is None for s in st), \
            "every card precondition is mapped with a matching text hash"
        assert set(R.REQUIRED_INTERPRETATIONS) <= set(cfg["interpretations"])
        assert cfg["preconditions"]["on_unverified"] == "refuse"
        assert R.preflight(cfg, root) == [] or all("input missing" in p or "frozen mapping" in p
                                                   for p in R.preflight(cfg, root))
        for drop in ("interpretations", "preconditions"):
            c2 = dict(cfg)
            c2[drop] = {} if drop == "interpretations" else {"checks": cfg["preconditions"]["checks"]}
            assert any("interpretations" in p or "card_map" in p for p in R.preflight(c2, root))
    for name in ("C1x_h15", "C2x_residual_core"):
        cfg = _cfg(name)
        assert cfg["confirmatory"] is False and cfg["preconditions"]["on_unverified"] == "record"


def test_interpretations_are_checked_against_settings_and_count_the_c_rounding_band():
    from src.regimes.core_cpi import published_pct_change
    cfg = _cfg("C1")
    feats = pd.DataFrame({"core_g12": [3.04, 3.06, 2.9, 3.0, np.nan]})
    # as build_features gives it: the same change from index levels, published to one decimal
    feats["core_g12_published"] = [published_pct_change(100.0 + x, 100.0) for x in feats["core_g12"]]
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


def test_preflight_refuses_a_confirmatory_config_without_one_decimal_rounding(tmp_path):
    """Director decision 8 (audit R2): a confirmatory config must name features.C.rounding: one_decimal."""
    root = _cards_root(tmp_path)
    for name in ("C1", "C2"):
        assert not [p for p in R.preflight(_cfg(name), root) if "rounding" in p]
        for value in (None, "none", "two_decimals"):
            cfg = _cfg(name)
            if value is None:
                del cfg["features"]["C"]["rounding"]
            else:
                cfg["features"]["C"]["rounding"] = value
            assert any("features.C.rounding: one_decimal" in p for p in R.preflight(cfg, root)), (name, value)
    for name in ("C1x_h15", "C2x_residual_core"):                   # exploratory variants use the same rule
        assert _cfg(name)["features"]["C"]["rounding"] == "one_decimal"


def test_unverified_card_precondition_takes_precedence_over_a_downgrade():
    """Audit R10: a downgrade applies only when every unmet card precondition is a failure the card downgrades."""
    card = {"preconditions": ["A text", "B text"]}
    cmap = [{"card_index": 0, "text_sha256": _sha("A text"), "checks": ["a"]},
            {"card_index": 1, "text_sha256": _sha("B text"), "checks": ["b"], "on_fail": "downgrade"}]
    cfg = {"preconditions": {"card_map": cmap}}
    for a in ("unverified", "fail"):
        cards = R.card_precondition_status(cfg, card, {"a": {"status": a}, "b": {"status": "fail_downgrade"}})
        stop, why = R._precondition_decision(cfg, cards, True)
        assert stop == "precondition_not_met" and "0 (" in why, a
    cards = R.card_precondition_status(cfg, card, {"b": {"status": "fail_downgrade"}})     # check a never ran
    assert R._precondition_decision(cfg, cards, True)[0] == "precondition_not_met"
    cards = R.card_precondition_status(cfg, card, {"a": {"status": "pass"}, "b": {"status": "fail_downgrade"}})
    assert R._precondition_decision(cfg, cards, True)[0] == "downgraded_exploratory"


def test_first_print_gate_rule():
    """Director decision 12 (audit R6): pass only with no mismatch, or under 10 percent mismatches each listed for hand
    review; 10 percent or more is parse_suspect and fails closed; the status is recomputed from the counts."""
    assert E.MAX_MISMATCH_SHARE == 0.10
    assert E.first_print_status(9, 9, 10) == "unverified"
    assert E.first_print_status(100, 100, 10) == "confirmed_not_revised"
    assert E.first_print_status(100, 91, 10) == "revisions_found_first_prints_archived"
    assert E.first_print_status(100, 90, 10) == "parse_suspect"
    assert E.first_print_status(100, 50, 10) == "parse_suspect"      # passed under the earlier half-match rule

    def rep(n, m, listed=None, review=True, **kw):
        # as the ingestor writes it: with complete first-print coverage (n series-quarters) and the windows of the
        # current sources.yaml, none applied (audit wave4_live_ingestion findings 1 and 4)
        out = {"status": E.first_print_status(n, m, 10), "compared": n, "matched": m, "min_compared": 10,
               "mismatched": [{"period": str(i)} for i in range(n - m if listed is None else listed)],
               "hand_review": {"required": review and n > m},
               "coverage": {"quarters_expected": n // 2, "quarters_with_parsed_first_print": n // 2,
                            "series_quarters_expected": n, "missing": []},
               "documented_windows": [dict(w, applied=False) for w in E.configured_windows(
                   C.source_settings(E.CATALOG_ID)["first_print_check"])]}
        out.update(kw)
        return out
    assert E.first_print_gate(rep(100, 100))[0] and E.first_print_gate(rep(100, 91))[0]
    gap = {"quarters_expected": 50, "quarters_with_parsed_first_print": 49, "series_quarters_expected": 100,
           "missing": [{"period": "2010-01-01", "reason": "no stored archived page"}]}
    for bad in (rep(100, 90), rep(100, 91, listed=8), rep(100, 91, review=False), rep(9, 9),
                rep(100, 50, status="revisions_found_first_prints_archived"), {"status": "confirmed_not_revised"},
                {}, None, rep(100, 100, coverage=None), rep(100, 100, coverage=gap),
                rep(100, 100, documented_windows=None), rep(100, 100, documented_windows=[])):
        assert E.first_print_gate(bad)[0] is False, bad
    assert "parse_suspect" in E.first_print_gate(rep(100, 90))[1]


def _set_first_print_counts(sub, n_mismatched):
    p = sub / R.DECILE_REPORT
    rep = json.loads(p.read_text())
    fpc = rep["first_print_check"]
    n = fpc["compared"]
    fpc.update(matched=n - n_mismatched, mismatched=[{"period": f"q{i}"} for i in range(n_mismatched)],
               status=E.first_print_status(n, n - n_mismatched, fpc["min_compared"]),
               hand_review={"required": n_mismatched > 0})
    p.write_text(json.dumps(rep))
    return n


def test_first_print_gate_on_the_ingest_report(synthetic_world, tmp_path):
    from src.features.pit import PointInTime
    root, world, tr = synthetic_world
    store = C.read_store(root)
    pit = PointInTime(store)
    cfg = _cfg("C1")
    rep = json.loads((root / R.DECILE_REPORT).read_text())
    assert rep["first_print_check"]["status"] == "confirmed_not_revised"
    chk = R.preconditions(cfg, pd.DataFrame(), pd.Series(dtype=bool), pit, root)["checks"][R.FIRST_PRINT_CHECK]
    assert chk["status"] == "pass" and chk["report_store_match"]["status"] == "pass"
    sub = _sub_root(root, tmp_path / "root")
    n = rep["first_print_check"]["compared"]
    k = -(-n // 10)                                                  # ten percent or more: parse_suspect
    _set_first_print_counts(sub, k - 1)
    chk = R.preconditions(cfg, pd.DataFrame(), pd.Series(dtype=bool), pit, sub)["checks"][R.FIRST_PRINT_CHECK]
    edited = json.loads((sub / R.DECILE_REPORT).read_text())["first_print_check"]
    assert E.first_print_gate(edited, root=sub)[0], chk["gate"]       # under ten percent: the gate rule passes
    # but the edited counts claim archived first prints that the store rows do not carry (audit wave4_live_ingestion
    # finding 1, cross-check of the counts against the hashed store rows), so the precondition is not met
    rows = chk["store_first_print_rows"]
    assert rows["status"] == "fail" and rows["expected"] == n and rows["archived_first_print_rows"] == 0
    assert chk["status"] == "unverified"
    _set_first_print_counts(sub, k)
    chk = R.preconditions(cfg, pd.DataFrame(), pd.Series(dtype=bool), pit, sub)["checks"][R.FIRST_PRINT_CHECK]
    assert chk["status"] == "unverified" and "parse_suspect" in chk["gate"]
    m = R.run_experiment(cfg, tmp_path / "run", sub, store=store)
    assert m["status"] == "precondition_not_met" and "threshold" not in m
    assert not (tmp_path / "run" / "mde.json").exists()


def test_first_print_report_is_a_hashed_input_tied_to_the_store(synthetic_world, tmp_path):
    """Director decision 11 (audit R5): the ingest report records the sha256 of the deciles rows it was written for, C1
    lists it among its hashed inputs, and preflight (and the gate in prepare) refuse when the store the run reads holds
    other deciles rows."""
    root, world, tr = synthetic_world
    cfg = _cfg("C1")
    assert R.DECILE_REPORT in cfg["inputs"]
    store = C.read_store(root)
    rep = json.loads((root / R.DECILE_REPORT).read_text())
    assert rep["store"]["source_rows_sha256"] == C.source_rows_sha256(store, R.DECILE_SOURCE)
    assert R.preflight(cfg, root) == []
    sub = _sub_root(root, tmp_path / "root")
    shutil.copyfile(root / "data" / "MANIFEST.csv", sub / "data" / "MANIFEST.csv")
    other = store.copy()                                       # another source's rows do not matter
    other.loc[other.index[other["source"] == "BLS_CPI"][0], "value"] += 1.0
    other.to_parquet(sub / "data" / "store" / "store.parquet", index=False)
    assert R.preflight(cfg, sub) == []
    changed = store.copy()
    changed.loc[changed.index[changed["source"] == R.DECILE_SOURCE][0], "value"] += 1.0
    changed.to_parquet(sub / "data" / "store" / "store.parquet", index=False)
    assert any(R.DECILE_REPORT in p and "decision 11" in p for p in R.preflight(cfg, sub))
    m = R.run_experiment(cfg, tmp_path / "run", sub, store=changed)
    chk = m["preconditions"]["checks"][R.FIRST_PRINT_CHECK]
    assert m["status"] == "precondition_not_met" and chk["report_store_match"]["status"] == "fail"
    # a report without a store hash refuses; a confirmatory C1 config without the report among its inputs refuses
    store.to_parquet(sub / "data" / "store" / "store.parquet", index=False)
    p = sub / R.DECILE_REPORT
    bare = json.loads(p.read_text())
    bare.pop("store")
    p.write_text(json.dumps(bare))
    assert any("no store hash" in x for x in R.preflight(cfg, sub))
    no_input = _cfg("C1")
    no_input["inputs"] = [x for x in no_input["inputs"] if x != R.DECILE_REPORT]
    assert any("hashed inputs" in x for x in R.preflight(no_input, root))
    assert not any("hashed inputs" in x for x in R.preflight(_cfg("C2"), root))   # C2 does not gate on first prints


def test_interpretation_code_constants_are_read_from_the_code(monkeypatch):
    """Director decision 13 (audit R7): code_constants come from the objects the code uses."""
    from src.features import curve, labor
    cc = R.interpretation_record(_cfg("C1"))["facts"]["code_constants"]
    spec = R.persistence_spec("x", 4)
    assert cc["hodrick_1b_dependent_variable"] == R.HODRICK_1B["dependent_variable"] == "r1q"
    assert cc["hodrick_1b_null_resid"] == R.HODRICK_1B["null_resid"]
    assert cc["ivx_dependent_variable"] == spec["ivx"]["dependent_variable"]
    assert cc["stambaugh_dependent_variable"] == spec["stambaugh"]["dependent_variable"]
    assert cc["stambaugh_controls"] == spec["stambaugh"]["controls"] and cc["ivx_controls"] == spec["ivx"]["controls"]
    assert cc["w_moments_include_current_quarter"] is labor.W_MOMENTS_INCLUDE_CURRENT_QUARTER
    assert cc["target_curve_row_tolerance_days"] == curve.TARGET_ROW_TOLERANCE_DAYS
    assert cc["lag_rx12_curve_row_tolerance_days"] == curve.LAG_RX12_ROW_TOLERANCE_DAYS
    monkeypatch.setattr(curve, "LAG_RX12_ROW_TOLERANCE_DAYS", 11)
    monkeypatch.setattr(R, "HODRICK_1B", {"dependent_variable": "r1q", "null_resid": "ols"})
    cc = R.interpretation_record(_cfg("C1"))["facts"]["code_constants"]
    assert cc["lag_rx12_curve_row_tolerance_days"] == 11 and cc["hodrick_1b_null_resid"] == "ols"


def test_limitations_flag_latest_only_store_rows():
    """Director decision 14 (audit R8): any series whose store rows carry vintage_mode latest_only is listed, from the
    rows themselves, in addition to the sources.yaml notes."""
    store = pd.DataFrame({"series_id": ["A", "A", "B", "D"], "available_at_rule": ["x", "x", "y", "z"],
                          "vintage_mode": ["latest_only", "latest_only", "snapshot+reconstructed",
                                           "snapshot+reconstructed"],
                          "source": ["SYNTH_SRC", "SYNTH_SRC", "BLS_CES_PAYROLLS", "SYNTH_SRC"],
                          "source_series_id": ["a", "a", "b", "d"]})
    lim = {(x["series"], x["kind"]) for x in R.limitations(R.availability_summary(store, {}))}
    assert lim == {("A", "latest_only_vintage"), ("B", "revised_series_at_latest_vintage")}


# ---------------------------------------------------------------------------------------------------------------
# end to end on the synthetic world
# ---------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("status", ["unverified", "parser_unreliable", "parse_suspect"])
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
    monkeypatch.setattr(R.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=0, stdout="1 passed in 0.01s"))
    store = C.read_store(root)
    orig = R.prepare

    def prep(c, r=None, store_=None):
        calls.append("prepare")
        return orig(c, sub, store=store)
    monkeypatch.setattr(R, "prepare", prep)
    rc = R.main(["experiments/C1/config.yaml"])
    return rc, calls, sub
