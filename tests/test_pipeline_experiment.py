"""End-to-end experiment tests on SYNTHETIC fixtures: a planted effect is recovered through src.run.run_experiment,
holdout data are refused, C2 refuses without a frozen mapping and downgrades without documented CE dates, and the
store rebuilds identically from raw files (the core of make reproduce). No test touches the repository's data,
governance state or trial counter: every root is a pytest temporary directory."""
import json

import numpy as np
import pandas as pd
import pytest
import yaml

from src import run as R
from src.ingestion import common as C
from src.ingestion.registry import rebuild_store
from src.models.walkforward import HoldoutError
from tests.test_pipeline_synthetic import BLS_SOURCES, HOLDOUT, REPO, build_world, synthetic_world  # noqa: F401

_RUNS: dict = {}


def _cfg(name, n_sims=200):
    c = yaml.safe_load((REPO / "experiments" / name / "config.yaml").read_text())
    c["mde"]["n_sims"] = n_sims
    return c


@pytest.fixture(scope="module")
def c1_run(synthetic_world, tmp_path_factory):
    if "c1" not in _RUNS:
        root, world, tr = synthetic_world
        out = tmp_path_factory.mktemp("c1_run")
        m = R.run_experiment(_cfg("C1"), out, root, store=C.read_store(root))
        _RUNS["c1"] = (out, m, world)
    return _RUNS["c1"]


def test_planted_effect_is_recovered_end_to_end(c1_run):
    out, m, world = c1_run
    assert m["status"] == "completed" and m["confirmatory_status"] == "valid"
    assert m["walk_forward"]["oos_r2"] > 0 and m["walk_forward"]["clark_west"]["p_value"] < 0.01
    assert m["walk_forward"]["first_origin_matches_design"] and m["design"]["realized_matches_design"]
    term = m["coefficients"]["terms"]["W_1mC"]["methods"]
    for meth in ("hodrick_1b", "nonoverlap_january"):
        assert abs(term[meth]["estimate"] - world.effect_b) < 4 * term[meth]["se"]
    assert term["newey_west"]["estimate"] > 0.5 * world.effect_b
    assert m["threshold"]["pass"] is True
    assert set(m["threshold"]["clauses"]) == {"oos_r2_positive", "clark_west", "sign_W_1mC", "subperiod_signs",
                                              "t_above_promotion", "loco", "holm"}
    assert m["holm"]["provisional"] is True                 # C2 has no result in this root: enters as p = 1
    assert m["mde"]["detectable"] in (True, False) and "mde_population_r2" in m["mde"]


def test_run_outputs_and_ordering(c1_run):
    out, m, world = c1_run
    for f in ("metrics.json", "predictions.parquet", "features.parquet", "mde.json", "preconditions.json", "log.txt"):
        assert (out / f).exists(), f
    json.loads((out / "metrics.json").read_text())             # strict JSON (no NaN)
    log = (out / "log.txt").read_text()
    assert log.index("MDE recorded before targets") < log.index("walk-forward")
    pred = pd.read_parquet(out / "predictions.parquet")
    assert {"y", "f_restricted", "f_unrestricted", "train_end", "C", "W_1mC"} <= set(pred.columns)
    assert (pred.index < HOLDOUT).all()
    assert (pred["train_end"] + pd.DateOffset(months=12) < pred.index).all()
    feats = pd.read_parquet(out / "features.parquet")
    assert feats.loc[feats["target_end"] >= HOLDOUT, "rx12"].isna().all()
    assert len(m["loco"]["rows"]) == 9


def test_run_uses_conservative_inference_and_explicit_embargo(c1_run):
    """Wave 4 audit fixes, end to end: the most conservative inference is the largest p across the registered methods
    (each from its own reference distribution), the promotion t is its normal equivalent, the Clark-West clauses use
    p = max(normal p, simulated-null p), the MDE is simulated at the Holm first-step level for the walk-forward's own
    training windows, and every training target ends (decision calendar) at least embargo_days before its test
    origin."""
    from scipy import stats
    out, m, _ = c1_run
    for term in m["coefficients"]["terms"].values():
        mc = term["most_conservative"]
        assert set(mc["p_by_method"]) >= {"newey_west", "hodrick_1b", "nonoverlap_january"}
        ps = [1.0 if p is None or not np.isfinite(p) else p for p in mc["p_by_method"].values()]
        assert mc["p_one_sided"] == max(ps)
        assert mc["t_normal_equivalent"] == pytest.approx(stats.norm.isf(mc["p_one_sided"]))
        for v in term["methods"].values():
            assert mc["t_normal_equivalent"] <= v["t_registered_direction"] + 1e-9
    assert m["threshold"]["clauses"]["t_above_promotion"]["value"] == pytest.approx(
        m["coefficients"]["terms"]["W_1mC"]["most_conservative"]["t_normal_equivalent"])
    cw = m["walk_forward"]["clark_west_size_check"]
    assert cw["status"] == "ok" and cw["p_conservative"] >= cw["p_normal"]
    assert m["threshold"]["clauses"]["clark_west"]["value"] == cw["p_conservative"]
    for r in m["loco"]["rows"]:
        if r["status"] == "ok":
            assert r["cw_p"] >= r["cw_p_normal"] and r["cw_p_simulated_null"] is not None
    mde = m["mde"]
    assert mde["alpha"] == pytest.approx(mde["alpha_config"] / mde["holm_family_size"])
    assert len(mde["design"]["train_sizes"]) == m["walk_forward"]["n_test"]
    pred = pd.read_parquet(out / "predictions.parquet")
    emb = m["design"]["embargo_days"]
    assert (pred["train_target_end"] + pd.Timedelta(days=emb) < pred.index).all()
    assert m["walk_forward"]["settings"]["target_end_source"] == "explicit"


def test_run_records_interpretations_limitations_and_card_preconditions(c1_run, synthetic_world):
    """Wave 4 audit fixes (findings 2, 5, 7): every card precondition passed before targets, every unrecorded reading
    is in metrics.json with its code facts, and the revised baseline series are flagged and listed as limitations."""
    out, m, world = c1_run
    _root = synthetic_world[0]                      # the root c1_run ran on (one shared synthetic world)
    pre = m["preconditions"]
    assert pre["binding_all_pass"] is True and [c["status"] for c in pre["card"]] == ["pass", "pass"]
    assert pre["checks"]["mde_recorded_before_targets"]["status"] == "pass"
    assert json.loads((out / "preconditions.json").read_text())["card"][1]["card_index"] == 1
    it = m["interpretations"]
    assert set(R.REQUIRED_INTERPRETATIONS) <= set(it["declared"])
    assert it["facts"]["c_rule_rounding_applied"] == "one_decimal"   # director decision 7
    assert isinstance(it["facts"]["c_rule_dates_classified_differently_unrounded_vs_one_decimal"], int)
    hod = m["coefficients"]["hodrick_1b"]
    assert hod["dependent_variable"] == "r1q" and hod["null_resid"] == "demean"
    spec = m["coefficients"]["persistence"]["by_term"]["W_1mC"]["specification"]
    assert spec["stambaugh"]["controls"] == [] and spec["ivx"]["dependent_variable"] == "r1q"
    assert all("spec" in s for s in m["subperiods"] if s.get("has_data"))
    # exact set: the two revised BLS baseline series (decision 4) and every Board curve series the fixture served and
    # the store carries (decision 15), each once, as a revised series at its latest vintage; no other entry
    params = C.source_settings("FRB_GSW_NOMINAL_CURVE")
    gsw = {f"GSW_{c}" for c in params["columns_params"] + params["columns_yields"] if c in world.curve.columns}
    store = C.read_store(_root)
    assert gsw == set(store.loc[store["source"] == "FRB_GSW_NOMINAL_CURVE", "series_id"])
    expected = {"CES_TOTAL_NONFARM_SA", "CPS_UNEMPLOYMENT_RATE_SA"} | gsw
    assert sorted((x["series"], x["kind"]) for x in m["limitations"]) == sorted(
        (s, "revised_series_at_latest_vintage") for s in expected)
    av = m["availability"]
    assert av["CES_TOTAL_NONFARM_SA"]["revised_values_at_latest_vintage"] is True
    assert av["CPI_U_NSA_CORE"]["revised_values_at_latest_vintage"] is False


def test_null_effect_is_not_promoted(tmp_path):
    root, world, tr = build_world(tmp_path / "null", effect_b=0.0, seed=21)
    m = R.run_experiment(_cfg("C1", n_sims=50), tmp_path / "run", root, store=C.read_store(root))
    assert m["status"] == "completed"
    assert m["threshold"]["pass"] is False


def test_holdout_observations_are_refused(synthetic_world, tmp_path):
    root, world, tr = synthetic_world
    store = C.read_store(root)
    leak = store.iloc[[0]].copy()
    leak["obs_date"] = pd.Timestamp("2024-02-01")
    leak["realtime_start"] = leak["available_at"] = leak["ingested_at"] = pd.Timestamp("2024-03-01")
    with pytest.raises(HoldoutError):
        R.run_experiment(_cfg("C1"), tmp_path / "run", root, store=pd.concat([store, leak], ignore_index=True))
    assert not (tmp_path / "run" / "mde.json").exists()
    rows = C.write_source(store[store["source"] == "BLS_CPI"].pipe(lambda s: pd.concat([s, leak.assign(
        source="BLS_CPI", series_id="CPI_U_NSA_ALL")], ignore_index=True)), "BLS_CPI", tmp_path)
    assert (rows["obs_date"] < HOLDOUT).all()


def test_c2_needs_a_frozen_mapping_then_runs(synthetic_world, tmp_path):
    root, world, tr = synthetic_world
    cfg = _cfg("C2")
    probs = R.preflight(cfg, root)
    assert any("frozen mapping missing" in p for p in probs)
    sub = tmp_path / "root"
    for rel in ("hypotheses", "governance"):
        import shutil
        shutil.copytree(root / rel, sub / rel)
    shutil.copytree(root / "data" / "store" / "reports", sub / "data" / "store" / "reports")
    (sub / "hypotheses/frozen/H-fiscal_inflation-02.mapping.yaml").write_text(
        yaml.safe_dump(cfg["mapping_proposal"], sort_keys=False))
    m = R.run_experiment(cfg, tmp_path / "run", sub, store=C.read_store(root))
    assert m["status"] == "completed" and m["mapping"]["frozen"] is True
    assert set(m["threshold"]["clauses"]) == {"oos_r2_positive", "clark_west", "sign_q_CE", "sign_q_plus_qK",
                                              "loco", "holm"}
    assert m["preconditions"]["checks"]["ce_documented_origins"]["status"] == "pass"
    assert "unweighted_mechanism" in m
    assert m["coefficients"]["persistence"]["by_term"]["q_CE"]["x_column"] == "q_x_1mK"


def test_c2_downgrades_before_target_load_without_documented_ce_dates(synthetic_world, tmp_path):
    root, world, tr = synthetic_world
    cfg = _cfg("C2")
    cfg["mapping"] = {"inline": cfg["mapping_proposal"]}
    store = C.read_store(root)
    ce = store["source"] == "BLS_CE_QUINTILE_SHARES"
    store.loc[ce, "available_at_rule"] = "lag:max_observed_release_lag"
    m = R.run_experiment(cfg, tmp_path / "run", root, store=store)
    assert m["status"] == "downgraded_exploratory"
    assert m["preconditions"]["checks"]["ce_documented_origins"]["n_nonoverlapping_documented"] == 0
    assert m["preconditions"]["card"][0]["status"] == "fail" and "threshold" not in m
    for f in ("mde.json", "predictions.parquet", "features.parquet"):
        assert not (tmp_path / "run" / f).exists()
    assert (tmp_path / "run" / "metrics.json").exists()


def test_store_rebuilds_identically_from_raw_files(synthetic_world, tmp_path):
    root, world, tr = synthetic_world
    out = tmp_path / "rebuilt.parquet"
    rebuild_store(BLS_SOURCES + ["FRB_GSW_NOMINAL_CURVE"], root=root, store_file=out)
    a = C.read_store(root).sort_values(["series_id", "obs_date", "available_at"]).reset_index(drop=True)
    b = pd.read_parquet(out).sort_values(["series_id", "obs_date", "available_at"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


def test_registry_family_and_reproduction_comparison(tmp_path):
    (tmp_path / "hypotheses").mkdir()
    (tmp_path / "hypotheses" / "registry.csv").write_text("id,timestamp\nH-a,x\nH-b,y\n")
    d = tmp_path / "experiments" / "B" / "runs" / "r1"
    d.mkdir(parents=True)
    (d / "metrics.json").write_text(json.dumps({"hypothesis_id": "H-b", "confirmatory": True, "status": "completed",
                                                "holm": {"own_family_p": 0.01}}))
    fam = R.registry_family_pvalues(tmp_path, "H-a", 0.03)
    assert fam["pvalues"] == [0.03, 0.01] and fam["complete"]
    fam = R.registry_family_pvalues(tmp_path, "H-c", 0.03)
    assert fam["pvalues"][0] == 1.0 and not fam["complete"]
    a = {"walk_forward": {"oos_r2": 0.1, "clark_west": {"p_value": 0.02}},
         "coefficients": {"terms": {"x": {"methods": {"newey_west": {"estimate": 1.0, "se": 0.5}}}}}}
    b = json.loads(json.dumps(a))
    b["coefficients"]["terms"]["x"]["methods"]["newey_west"]["se"] = 0.6
    cmp = R._compare(a, b)
    assert cmp["x.newey_west.se"]["delta"] == pytest.approx(0.1) and cmp["oos_r2"]["delta"] == 0.0


def test_configs_match_frozen_cards():
    for name, card in (("C1", "H-rates_front_end-01"), ("C2", "H-fiscal_inflation-02")):
        cfg = yaml.safe_load((REPO / "experiments" / name / "config.yaml").read_text())
        frozen = yaml.safe_load((REPO / "hypotheses" / "frozen" / f"{card}.yaml").read_text())
        assert cfg["hypothesis_id"] == frozen["id"] and cfg["confirmatory"] is True
        assert cfg["target"]["horizon_months"] == frozen["horizon_months"]
        assert cfg["walk_forward"]["cw_lags"] >= 6 and cfg["inference"]["nw_lags"] >= 6
        assert cfg["walk_forward"]["first_origin"]["n_min_nonoverlapping"] == 10
    for name in ("C1x_h15", "C2x_residual_core"):
        cfg = yaml.safe_load((REPO / "experiments" / name / "config.yaml").read_text())
        assert cfg["confirmatory"] is False
