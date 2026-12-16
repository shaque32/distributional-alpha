"""Entry point for every recorded result: python -m src.run experiments/<id>/config.yaml (spec section 10).

Run contract (Wave 0, with the Wave 4 precondition gate): refuse on a dirty git tree; run tests/test_leakage.py and
tests/test_known_answer.py and refuse if they fail, and the filled-in tests/test_known_answer_published.py and
tests/test_schema_contracts.py, refusing if any fails or skips (decision 18); run steps 1 to 4 below (prepare(): no target value) and, if a
confirmatory config's card preconditions are not all met, record the stop under experiments/<id>/precondition_checks/
without counting a trial and stop; otherwise create experiments/<id>/runs/<UTC timestamp>/; increment the trial
counter; write run_meta.json with the resolved config, git SHA, lockfile hash, seed, sha256 of every input and the
trial number. A preflight (inputs exist, frozen card and frozen mapping present; a confirmatory config records every
required interpretation, sets features.C.rounding: one_decimal, maps the card's preconditions to checks and, where the
first-print check is mapped, lists its ingest report among the hashed inputs; an ingest report among the inputs must
record the store rows the run reads) refuses before anything is counted.

Preconditions (audit wave4_pipeline finding 2): every precondition of the frozen card is mapped in the config
(preconditions.card_map, matched by the sha256 of the card text) to checks run by code. For a confirmatory config a
card precondition that failed, could not be verified, or is not mapped stops the run before any target value: no pass
or fail is reported, status "precondition_not_met" (or "downgraded_exploratory" where the card says so and every unmet
card precondition is such a failure; an unverified one takes precedence, audit R10) and no trial is counted.
Exploratory configs record the same statuses and continue.

Experiment body (builder, Wave 4), run_experiment():
  1. load the frozen card, the store and (C2) the frozen mapping; refuse holdout observations;
  2. build every feature through src.asof.as_of at each decision date (src/features/design.py);
  3. preconditions (C1: decile history start and revision status, the first-print gate re-verifying every
     documented-revision flag from the current sources.yaml and the MANIFEST-listed pages and requiring full
     first-print coverage, and the MDE of step 4; C2: CE tables with
     documented release dates give at least ten non-overlapping origins, else the test is downgraded to exploratory
     and stops here); each card precondition is pass, fail or unverified -> preconditions.json; the readings of the
     card that no recorded decision covers (config `interpretations`) and the run's limitations go into metrics.json;
  4. the walk-forward design is fixed from dates and features only (src.models.walkforward.design_from_dates: first
     origin and every training window, with the explicit embargo rule target_end(s) + embargo_days < t, target_end
     = the decision date horizon months later), and the minimum detectable effect is simulated for exactly that
     design at the Holm first-step level alpha / (registry family size) (min_detectable_oos_r2_by_simulation) ->
     mde.json, before any target value is computed;
  5. targets (rx12, r1q) from the curve with the holdout rule; expanding walk-forward OLS against the nested baseline
     with one-sided Clark-West; in-sample coefficient inference (Newey-West, Hodrick 1B on r1q, non-overlapping
     January regression; Stambaugh and IVX where the card asks); the most conservative inference per sign term is the
     method with the largest one-sided p (each p from its own reference distribution; a registered method that
     cannot be computed counts as p = 1); subperiod signs; leave-one-cycle-out; Holm across the registry; every
     threshold clause marked pass or fail -> metrics.json, predictions.parquet, features.parquet, log.txt.

Reproduction: python -m src.run --reproduce <experiment id | hypothesis id> [--fetch] rebuilds the store from the raw
files in data/MANIFEST.csv (sha256 verified; --fetch re-downloads first) into its own store file, whose ingest reports
are written beside it (the canonical, hashed reports are left unchanged and the run checks them against the rebuilt
rows; audit wave4_live_ingestion finding 10), reruns each matching config into
experiments/<id>/reproductions/<timestamp>/ without counting a trial (it refuses configs whose hash has no counted
run), and compares coefficient, standard error, OOS R-squared and Clark-West p with the recorded run.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
import math
import os
import re
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OK_STATUSES = ("completed", "downgraded_exploratory")


def _sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _cfg_hash(cfg: dict) -> str:
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [jsonable(v) for v in o]
    if isinstance(o, pd.DataFrame):
        return jsonable(o.to_dict("records"))
    if isinstance(o, pd.Series):
        return jsonable(o.to_dict())
    if isinstance(o, (pd.Timestamp, np.datetime64)):
        return None if pd.isna(o) else pd.Timestamp(o).isoformat()
    if o is pd.NaT:
        return None
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (dt.date, dt.datetime, pd.Timedelta)):
        return o.isoformat()
    if isinstance(o, (np.str_,)):
        return str(o)
    return o


def _write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(jsonable(obj), indent=2, sort_keys=False, allow_nan=False) + "\n")


# ---------------------------------------------------------------------------------------------------------------
# preflight (before a trial is counted)
# ---------------------------------------------------------------------------------------------------------------
DECILE_SOURCE = "BLS_CPS_WEEKLY_EARNINGS_DECILES"
DECILE_REPORT = f"data/store/reports/{DECILE_SOURCE}/ingest_report.json"
FIRST_PRINT_CHECK = "decile_not_revised_or_first_prints"


def _first_print_gated(cfg: dict) -> bool:
    """Whether the config maps the first-print check to a card precondition (C1's first-print gate)."""
    return any(FIRST_PRINT_CHECK in (e.get("checks") or [])
               for e in (cfg.get("preconditions") or {}).get("card_map") or [])


def report_store_match(rep: dict, store: pd.DataFrame) -> dict:
    """Director decision 11: the first-print ingest report must have been written for the store rows the run reads.
    Compares the report's store.source_rows_sha256 with the same hash of the deciles rows of `store`."""
    from src.ingestion.common import source_rows_sha256
    want = ((rep or {}).get("store") or {}).get("source_rows_sha256")
    if not want:
        return {"status": "fail", "reason": "the ingest report records no store hash (store.source_rows_sha256)"}
    got = source_rows_sha256(store, DECILE_SOURCE)
    return {"status": "pass" if got == want else "fail", "recorded_source_rows_sha256": want,
            "store_source_rows_sha256": got, "recorded_store_path": rep["store"].get("path"),
            **({} if got == want else {"reason": "the ingest report was written for other store rows than the run "
                                                 "reads; rebuild the source"})}


def first_print_rows_match(fpc: dict, store: pd.DataFrame) -> dict:
    """Cross-check of the first-print counts against the store rows the run reads (audit wave4_live_ingestion finding
    1, optional part): with status revisions_found_first_prints_archived every compared first print is stored once as
    an archived_first_print row of the deciles source; with any other status none is."""
    fpc = fpc or {}
    rows = store.loc[store["source"] == DECILE_SOURCE] if len(store) else store
    got = int((rows["available_at_rule"] == "archived_first_print").sum()) if len(rows) else 0
    want = int(fpc.get("compared", 0) or 0) if fpc.get("status") == "revisions_found_first_prints_archived" else 0
    out = {"status": "pass" if got == want else "fail", "archived_first_print_rows": got, "expected": want}
    if got != want:
        out["reason"] = "the store's archived first-print rows do not match the report's compared count"
    return out


def preflight(cfg: dict, root: Path = ROOT) -> list[str]:
    problems = []
    if cfg.get("confirmatory"):
        missing = [k for k in REQUIRED_INTERPRETATIONS if k not in (cfg.get("interpretations") or {})]
        if missing:
            problems.append(f"confirmatory config does not record the interpretations {missing}")
        rounding = _resolve_setting(cfg, "features.C.rounding")
        if rounding != "one_decimal":
            problems.append(f"confirmatory config must set features.C.rounding: one_decimal (director decision 8), "
                            f"got {rounding!r}")
        card_p = root / cfg.get("frozen_card", "")
        card = yaml.safe_load(card_p.read_text()) if card_p.is_file() else {}
        if (card or {}).get("preconditions") and not (cfg.get("preconditions") or {}).get("card_map"):
            problems.append("confirmatory config maps no card precondition to a check (preconditions.card_map)")
        if _first_print_gated(cfg) and DECILE_REPORT not in (cfg.get("inputs") or []):
            problems.append(f"confirmatory config maps {FIRST_PRINT_CHECK} to a card precondition but does not list "
                            f"{DECILE_REPORT} among its hashed inputs (director decision 11)")
    for p in cfg.get("inputs", []):
        if not (root / p).exists():
            problems.append(f"input missing: {p}")
    rep_p, store_p = root / DECILE_REPORT, root / cfg.get("store", "data/store/store.parquet")
    if DECILE_REPORT in (cfg.get("inputs") or []) and rep_p.is_file() and store_p.is_file():
        chk = report_store_match(json.loads(rep_p.read_text()), pd.read_parquet(store_p))
        if chk["status"] != "pass":
            problems.append(f"{DECILE_REPORT}: {chk['reason']} (director decision 11)")
    if not (root / cfg["frozen_card"]).exists():
        problems.append(f"frozen card missing: {cfg['frozen_card']}")
    m = cfg.get("mapping") or {}
    if m.get("frozen_file") and not (root / m["frozen_file"]).exists():
        problems.append(f"frozen mapping missing: {m['frozen_file']} (the director freezes it from "
                        f"experiments/<id>/config.yaml mapping_proposal before any target data load)")
    return problems


# ---------------------------------------------------------------------------------------------------------------
# small statistics helpers (all inference comes from src.evaluation.inference)
# ---------------------------------------------------------------------------------------------------------------
def _ols(y: np.ndarray, X: np.ndarray):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return b, y - X @ b


def _ar1(x: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 5 or np.std(x[:-1]) == 0:
        return float("nan")
    b, _ = _ols(x[1:], np.column_stack([np.ones(len(x) - 1), x[:-1]]))
    return float(b[1])


def _contiguous(dates: pd.DatetimeIndex, step_months: int = 3) -> bool:
    from src.features.calendar import shift_decision_date
    return all(shift_decision_date(a, step_months) == b for a, b in zip(dates[:-1], dates[1:]))


def _p_max(ps) -> float:
    """Largest p-value; a missing or non-finite p counts as 1 (the conservative bound)."""
    vals = [1.0 if (p is None or not np.isfinite(float(p))) else float(p) for p in ps]
    return float(max(vals)) if vals else 1.0


def _p_one_sided(t: float, dof: int | None = None) -> float:
    if not np.isfinite(t):
        return float("nan")
    return float(stats.t.sf(t, dof)) if dof else float(stats.norm.sf(t))


def _combo(beta, cov, idx: list[int]):
    c = np.zeros(len(beta))
    c[idx] = 1.0
    est = float(c @ beta)
    se = float(np.sqrt(max(c @ cov @ c, 0.0)))
    return est, se


# ---------------------------------------------------------------------------------------------------------------
# experiment
# ---------------------------------------------------------------------------------------------------------------
class PreconditionFailed(RuntimeError):
    pass


def _logger(run_dir: Path) -> logging.Logger:
    lg = logging.getLogger(f"src.run.{run_dir}")
    lg.setLevel(logging.INFO)
    lg.handlers.clear()
    h = logging.FileHandler(run_dir / "log.txt")
    fmt = logging.Formatter("%(asctime)sZ %(levelname)s %(message)s")
    fmt.converter = time.gmtime
    h.setFormatter(fmt)
    lg.addHandler(h)
    lg.propagate = False
    return lg


def load_mapping(cfg: dict, root: Path):
    from src.features import ce_mapping
    m = cfg.get("mapping")
    if not m:
        return None, None
    if m.get("frozen_file"):
        mp, sha = ce_mapping.load(root / m["frozen_file"])
        return mp, {"file": m["frozen_file"], "sha256": sha, "frozen": True}
    if m.get("inline"):
        mp = ce_mapping.validate(m["inline"])
        return mp, {"file": None, "sha256": hashlib.sha256(json.dumps(mp, sort_keys=True).encode()).hexdigest(),
                    "frozen": False}
    raise ValueError("mapping needs frozen_file or inline")


def registry_family_pvalues(root: Path, own_id: str, own_p: float, exclude_run: Path | None = None) -> dict:
    """Family p-values across hypotheses/registry.csv: own p plus the latest completed confirmatory run of every
    other registered hypothesis; a hypothesis without a result enters with p = 1 (the conservative bound)."""
    reg = root / "hypotheses" / "registry.csv"
    ids = list(pd.read_csv(reg)["id"]) if reg.exists() else [own_id]
    if own_id not in ids:
        ids.append(own_id)
    found = {}
    for mf in sorted((root / "experiments").glob("*/runs/*/metrics.json")):
        if exclude_run is not None and mf.parent == exclude_run:
            continue
        try:
            m = json.loads(mf.read_text())
        except Exception:
            continue
        if m.get("confirmatory") and m.get("status") == "completed" and m.get("hypothesis_id") in ids:
            p = (m.get("holm") or {}).get("own_family_p")
            if p is not None:
                found[m["hypothesis_id"]] = (mf.parent.name, float(p), str(mf.parent))
    pv, src = [], {}
    for h in ids:
        if h == own_id:
            pv.append(own_p)
            src[h] = "this run"
        elif h in found:
            pv.append(found[h][1])
            src[h] = found[h][2]
        else:
            pv.append(1.0)
            src[h] = "no result yet: p = 1 (conservative)"
    return {"ids": ids, "pvalues": pv, "sources": src, "complete": all(h in found or h == own_id for h in ids)}


class _ListHandler(logging.Handler):
    """Collects formatted log lines before the run directory exists (prepare() runs before the trial is counted)."""

    def __init__(self):
        super().__init__()
        self.lines: list[str] = []
        fmt = logging.Formatter("%(asctime)sZ %(levelname)s %(message)s")
        fmt.converter = time.gmtime
        self.setFormatter(fmt)

    def emit(self, record):
        self.lines.append(self.format(record))


STOP_STATUSES = ("precondition_not_met", "downgraded_exploratory")


def card_precondition_status(cfg: dict, card: dict, checks: dict) -> list[dict]:
    """One entry per precondition of the frozen card (in card order), evaluated from the config's card_map.

    A card precondition with no mapping, a mapping whose text_sha256 does not match the card text, or a mapped check
    that was not run is "unverified". Otherwise "pass" if every mapped check passed, "fail" if any failed,
    "pending" if the only open check is one evaluated later in prepare() (the MDE), else "unverified"."""
    items = list(card.get("preconditions") or [])
    cmap = {}
    for e in (cfg.get("preconditions", {}) or {}).get("card_map") or []:
        i = int(e["card_index"])
        if i < 0 or i >= len(items):
            raise ValueError(f"preconditions.card_map names card precondition {i}; the card has {len(items)}")
        cmap[i] = e
    out = []
    for i, text in enumerate(items):
        sha = hashlib.sha256(str(text).encode()).hexdigest()[:16]
        e = cmap.get(i)
        rec = {"card_index": i, "text": text, "text_sha256": sha, "binding": True,
               "on_fail": (e or {}).get("on_fail", "refuse"), "checks": list((e or {}).get("checks") or [])}
        if e is None or not rec["checks"]:
            rec.update(status="unverified", reason="no check is mapped to this card precondition in the config")
        elif str(e.get("text_sha256", "")) != sha:
            rec.update(status="unverified", reason="config card_map text_sha256 does not match the frozen card text")
        else:
            st = {c: (checks.get(c) or {}).get("status", "not run") for c in rec["checks"]}
            rec["check_status"] = st
            vals = set(st.values())
            if vals == {"pass"}:
                rec["status"] = "pass"
            elif vals & {"fail", "fail_downgrade"}:
                rec["status"] = "fail"
            elif vals <= {"pass", "pending"}:
                rec["status"] = "pending"
            else:
                rec["status"] = "unverified"
        out.append(rec)
    return out


def _precondition_decision(cfg: dict, cards: list[dict], confirmatory: bool) -> tuple[str | None, str | None]:
    """(stop status or None, reason). Confirmatory: any binding card precondition failed or unverified stops the run
    before any target value; the downgrade applies only if every unmet card precondition is a failure the card
    downgrades, so an unverified (or refusing) one takes precedence and gives precondition_not_met, exit 1 (audit R10);
    exploratory: recorded only, unless the config sets on_unverified: refuse."""
    bad = [c for c in cards if c["status"] in ("fail", "unverified")]
    if not bad:
        return None, None
    down = [c for c in bad if c["status"] == "fail" and c.get("on_fail") == "downgrade"]
    if confirmatory or (cfg.get("preconditions", {}) or {}).get("on_unverified", "record") == "refuse":
        if down and confirmatory and len(down) == len(bad):
            return "downgraded_exploratory", "card precondition failed; the card downgrades the test to exploratory: " \
                + "; ".join(c["text"][:120] for c in down)
        return "precondition_not_met", "card precondition(s) " + ", ".join(
            f"{c['card_index']} ({c['status']})" for c in bad) + " not met: no pass or fail is reported"
    return None, None


def _resolve_setting(cfg: dict, path: str):
    cur = cfg
    for k in str(path).split("."):
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def interpretation_record(cfg: dict, feats: pd.DataFrame | None = None) -> dict:
    """The readings of the frozen card that the config declares (config `interpretations`), each checked against the
    setting the code uses (a mismatch refuses the run before anything is counted), plus facts computed from features
    only (no target): how many decision dates the C rounding reading decides (core_g12 against core_g12_published,
    both from build_features). code_constants are read from the objects the code uses (director decision 13)."""
    from src.features import curve, labor
    from src.features.design import c_rounding
    from src.regimes.core_cpi import regime_c
    decl = dict(cfg.get("interpretations") or {})
    for k, v in decl.items():
        if isinstance(v, dict) and v.get("setting") is not None and "value" in v:
            got = _resolve_setting(cfg, v["setting"])
            if got != v["value"]:
                raise ValueError(f"interpretation {k}: declared {v['setting']} = {v['value']!r} but the config "
                                 f"sets {got!r}")
    spec = persistence_spec("<term column>", 4)
    facts = {"code_constants": {"hodrick_1b_dependent_variable": HODRICK_1B["dependent_variable"],
                                "hodrick_1b_null_resid": HODRICK_1B["null_resid"],
                                "ivx_dependent_variable": spec["ivx"]["dependent_variable"],
                                "ivx_controls": spec["ivx"]["controls"],
                                "stambaugh_dependent_variable": spec["stambaugh"]["dependent_variable"],
                                "stambaugh_controls": spec["stambaugh"]["controls"],
                                "w_moments_include_current_quarter": labor.W_MOMENTS_INCLUDE_CURRENT_QUARTER,
                                "target_curve_row_tolerance_days": curve.TARGET_ROW_TOLERANCE_DAYS,
                                "lag_rx12_curve_row_tolerance_days": curve.LAG_RX12_ROW_TOLERANCE_DAYS}}
    rounding = c_rounding(cfg)
    facts["c_rule_rounding_applied"] = rounding
    if feats is not None and {"core_g12", "core_g12_published"} <= set(feats.columns):
        thr = float(cfg.get("features", {}).get("C", {}).get("threshold_pct", 3.0))
        a = regime_c(feats["core_g12"].to_numpy(dtype=float), thr)
        b = regime_c(feats["core_g12_published"].to_numpy(dtype=float), thr)
        ok = np.isfinite(a) & np.isfinite(b)
        facts["c_rule_dates_classified_differently_unrounded_vs_one_decimal"] = int((a[ok] != b[ok]).sum())
        facts["c_rule_dates_with_core_change"] = int(ok.sum())
    return {"declared": decl, "facts": facts,
            "note": "readings not covered by a recorded decision (audit/wave4_pipeline.md finding 7 and related "
                    "findings), recorded before any target data load; changing one after target data are loaded is a "
                    "new trial"}


REQUIRED_INTERPRETATIONS = ("c_rule_rounding", "hodrick_series", "subperiod_specification", "w_standardization",
                            "stambaugh_ivx", "target_and_lag_tolerance", "undated_period_availability",
                            "curve_baseline_lag", "revised_baseline_series")


def prepare(cfg: dict, root: Path = ROOT, store: pd.DataFrame | None = None) -> dict:
    """Steps 1 to 4 (card, store, mapping, features, preconditions, design, MDE): no target value is computed and
    nothing is counted. main() calls this before the trial counter moves; a confirmatory config whose binding card
    preconditions are not all met stops here (ctx["stop"]) and is recorded without a trial."""
    from src.asof import validate_store
    from src.features.calendar import decision_dates
    from src.features.design import AUX, FWD, build_features, realizable
    from src.features.pit import PointInTime
    from src.ingestion.common import holdout_open, holdout_start
    from src.models import walkforward as wf

    handler = _ListHandler()
    log = logging.getLogger(f"src.run.prepare.{id(handler)}")
    log.setLevel(logging.INFO)
    log.handlers.clear()
    log.addHandler(handler)
    log.propagate = False
    ctx: dict = {"log_lines": handler.lines, "stop": None}
    m: dict = {"experiment_id": cfg["experiment_id"], "hypothesis_id": cfg["hypothesis_id"],
               "confirmatory": bool(cfg.get("confirmatory", False)), "status": "running",
               "trial_number": None, "config_sha256": _cfg_hash(cfg)}
    ctx["m"] = m

    # 1. card, store, mapping ------------------------------------------------------------------------------------
    card_path = root / cfg["frozen_card"]
    card = yaml.safe_load(card_path.read_text())
    if card.get("id") != cfg["hypothesis_id"]:
        raise ValueError(f"frozen card id {card.get('id')} != config hypothesis_id {cfg['hypothesis_id']}")
    m["frozen_card"] = {"path": cfg["frozen_card"], "sha256": _sha_file(card_path)}
    if store is None:
        store = pd.read_parquet(root / cfg["store"])
    validate_store(store)
    hs = holdout_start(root)
    if not holdout_open() and len(store) and (pd.to_datetime(store["obs_date"]) >= hs).any():
        raise wf.HoldoutError(f"store holds observations on or after holdout_start {hs.date()}")
    pit = PointInTime(store)
    mapping, mapping_info = load_mapping(cfg, root)
    m["mapping"] = mapping_info
    log.info("store rows %d, series %d", len(store), store["series_id"].nunique())

    # 2. features ------------------------------------------------------------------------------------------------
    dc = cfg.get("decision", {})
    start = dc.get("sample_start") or "1960-01-01"
    dates = decision_dates(start, hs - pd.Timedelta(days=1), tuple(dc.get("months", (1, 4, 7, 10))))
    feats = build_features(pit, dates, cfg, mapping)
    regime = cfg.get("regime_column", "C")
    preds = list(cfg["predictors"])
    base = list(cfg["baseline"])
    cpc = cfg.get("features", {}).get("cp", {})
    fwd, aux = list(cpc.get("fwd", FWD)), list(cpc.get("aux", AUX))
    use_cp = "cp" in base
    need = [c for c in base if c != "cp"] + preds + [regime] + (fwd if use_cp else [])
    complete = feats[need].notna().all(axis=1)
    if not complete.any():
        raise ValueError("no decision date has every feature")
    first = complete[complete].index.min()
    sample = feats.loc[feats.index >= first]
    dropped = sample.index[~complete.loc[sample.index]]
    sample = sample.loc[complete.loc[sample.index]]
    log.info("sample %s to %s, %d dates, %d incomplete dates dropped", sample.index.min().date(),
             sample.index.max().date(), len(sample), len(dropped))
    m["interpretations"] = interpretation_record(cfg, sample)
    m["availability"] = availability_summary(store, cfg)
    rep_p = root / DECILE_REPORT
    fpc = (json.loads(rep_p.read_text()).get("first_print_check") or {}) if rep_p.is_file() else {}
    m["limitations"] = limitations(m["availability"], store, cfg, fpc)

    # 3. preconditions from data (no target) ------------------------------------------------------------------------
    real = realizable(pit, sample.index, cfg, hs)
    hm = int(cfg.get("target", {}).get("horizon_months", 12))
    tend = target_ends(sample.index, hm)
    pre = preconditions(cfg, sample, real, pit, root, tend)
    pre["checks"]["mde_recorded_before_targets"] = {"status": "pending",
                                                    "rule": "MDE simulated for this design before any target value"}
    pre["card"] = card_precondition_status(cfg, card, pre["checks"])
    stop, why = _precondition_decision(cfg, pre["card"], m["confirmatory"])
    ctx.update({"card": card, "store": store, "pit": pit, "mapping": mapping, "hs": hs, "sample": sample,
                "real": real, "dropped": dropped, "regime": regime, "preds": preds, "base": base, "fwd": fwd,
                "aux": aux, "use_cp": use_cp, "hm": hm, "tend": tend, "pre": pre})
    if stop is None:
        # 4. design and MDE, before any target value ------------------------------------------------------------
        wc = cfg.get("walk_forward", {})
        emb, cwl = int(wc.get("embargo_days", 7)), int(wc.get("cw_lags", 6))
        fo = wc.get("first_origin", {})
        rule = wf.min_nonoverlapping_rule(int(fo.get("n_min_nonoverlapping", 10)), hm,
                                          condition=lambda tr: tr[regime] == float(fo.get("regime_value", 0)),
                                          target_end=tend)
        wfd = wf.design_from_dates(sample, real, hm, rule, embargo_days=emb, target_end=tend)
        m["design"] = {"first_decision_date": sample.index.min(), "last_decision_date": sample.index.max(),
                       "n_decision_dates": len(sample), "n_realizable_targets": int(real.sum()),
                       "last_realizable_origin": real[real].index.max(), "incomplete_dates_dropped": list(dropped),
                       "first_forecast_origin_from_dates": wfd["first_origin"], "embargo_days": emb, "cw_lags": cwl,
                       "embargo_rule": "training origin s used for test origin t iff target_end(s) + embargo_days < t; "
                                       "target_end(s) = decision date horizon_months after s (shift_decision_date)",
                       "horizon_months": hm, "holdout_start": hs, "regime_column": regime, "predictors": preds,
                       "baseline": base}
        mde = compute_mde(cfg, sample, real, wfd, preds, base, regime, root)
        ok = bool(mde.get("design")) and "grid" in mde
        pre["checks"]["mde_recorded_before_targets"] = {
            "status": "pass" if ok else "fail", "rule": "MDE simulated for this design before any target value",
            "mde_status": mde.get("status", "computed"), "detectable": mde.get("detectable")}
        pre["card"] = card_precondition_status(cfg, card, pre["checks"])
        stop, why = _precondition_decision(cfg, pre["card"], m["confirmatory"])
        log.info("MDE computed from dates and features only: %s",
                 {k: mde.get(k) for k in ("mde_population_r2", "detectable")})
        ctx.update({"emb": emb, "cwl": cwl, "rule": rule, "wfd": wfd, "first_test": wfd["first_origin"],
                    "mde": mde})
    else:
        pre["checks"]["mde_recorded_before_targets"] = {
            "status": "not evaluated", "rule": "MDE simulated for this design before any target value",
            "reason": "an earlier card precondition was not met"}
    binding = [c for c in pre["card"] if c["binding"]]
    pre["binding_all_pass"] = all(c["status"] == "pass" for c in binding)
    pre["enforcement"] = ("confirmatory: every card precondition must pass before any target value; otherwise the "
                          "run stops, is recorded without a trial and reports no pass or fail" if m["confirmatory"]
                          else "exploratory: preconditions recorded, not enforced")
    pre["stop"] = stop
    pre["stop_reason"] = why
    m["preconditions"] = pre
    ctx["stop"] = stop
    if stop is not None:
        m["status"] = stop
        m["confirmatory_status"] = stop
        m["note"] = why
        log.warning("stopped before any target value: %s", why)
    else:
        m["confirmatory_status"] = "valid" if m["confirmatory"] else "exploratory"
    return ctx


def run_experiment(cfg: dict, run_dir: Path, root: Path = ROOT, store: pd.DataFrame | None = None,
                   trial_number: int | None = None, prepared: dict | None = None) -> dict:
    from src.evaluation import inference as inf
    from src.features.design import build_targets, full_sample_cp, make_cp_feature_fn
    from src.models import walkforward as wf

    ctx = prepared if prepared is not None else prepare(cfg, root, store)
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    with open(run_dir / "log.txt", "a") as f:
        f.writelines(ln + "\n" for ln in ctx["log_lines"])
    log = _logger(run_dir)
    alpha = float(cfg.get("inference", {}).get("alpha", 0.05))
    m = ctx["m"]
    m["trial_number"] = trial_number
    m["trial_counted"] = trial_number is not None
    pre = ctx["pre"]
    _write_json(run_dir / "preconditions.json", pre)
    if ctx["stop"] is not None:
        _write_json(run_dir / "metrics.json", m)
        log.warning("no target value computed; status %s", m["status"])
        return m
    if m["confirmatory"] and not pre.get("binding_all_pass"):
        raise PreconditionFailed("confirmatory run reached step 4 with a card precondition not met")
    store, pit, hs, sample, real = ctx["store"], ctx["pit"], ctx["hs"], ctx["sample"], ctx["real"]
    regime, preds, base, fwd, aux, use_cp = (ctx["regime"], ctx["preds"], ctx["base"], ctx["fwd"], ctx["aux"],
                                             ctx["use_cp"])
    hm, tend, emb, cwl, rule, first_test, mde = (ctx["hm"], ctx["tend"], ctx["emb"], ctx["cwl"], ctx["rule"],
                                                 ctx["first_test"], ctx["mde"])
    _write_json(run_dir / "mde.json", mde)
    m["mde"] = mde
    log.info("MDE recorded before targets: %s", {k: mde.get(k) for k in ("mde_population_r2", "detectable")})

    # 5. targets ---------------------------------------------------------------------------------------------------
    tg = build_targets(pit, sample.index, cfg, hs)
    data = sample.join(tg)
    if "target_end" in data and not np.array_equal(pd.DatetimeIndex(data["target_end"]).as_unit("ns").asi8,
                                                   pd.DatetimeIndex(tend.values).as_unit("ns").asi8):
        raise ValueError("target windows of the built targets differ from the decision-calendar target ends")
    if cfg.get("target", {}).get("source", "gsw") == "gsw":
        m["curve_contract"] = _curve_contract(pit)
    realized = data["rx12"].notna()
    if not realized.equals(real.reindex(data.index).fillna(False)):
        log.warning("realized targets differ from the date-based design (%d vs %d)", realized.sum(), real.sum())
        m["design"]["realized_matches_design"] = False
    else:
        m["design"]["realized_matches_design"] = True
    if use_cp:
        data["cp"] = full_sample_cp(data, fwd, aux)        # in-sample version; the walk-forward re-estimates it
    m["effective_sample"] = effective_sample(data, regime, root, tend)
    m["unconditional_mean_rx12"] = _mean_with_nw(data.loc[realized, "rx12"].to_numpy(), cwl)

    # 6. walk-forward ---------------------------------------------------------------------------------------------
    cols = ["rx12"] + base + preds + ([regime] if regime not in base else []) + (fwd + aux if use_cp else [])
    cols = list(dict.fromkeys(cols))
    wdata = data[cols]
    fn = make_cp_feature_fn("cp", fwd, aux) if use_cp else None
    res = wf.walk_forward(wdata, "rx12", base, preds, hm, rule, embargo_days=emb, target_end=tend, cw_lags=cwl,
                          feature_fn=fn)
    m["walk_forward"] = {"first_origin": res.first_origin, "n_test": res.n_test, "oos_r2": res.oos_r2,
                         "clark_west": res.clark_west, "cw_lags": res.cw_lags,
                         "first_origin_matches_design": bool(res.first_origin == first_test),
                         "settings": res.settings}
    m["walk_forward"]["clark_west_size_check"] = clark_west_size_check(cfg, mde, res, alpha)
    log.info("walk-forward: first origin %s, n_test %d", res.first_origin.date(), res.n_test)

    # 7. in-sample coefficient inference ---------------------------------------------------------------------------
    m["coefficients"] = coefficient_inference(cfg, data, base, preds, regime, alpha, tend)

    # 8. subperiods, LOCO, supplementary --------------------------------------------------------------------------
    m["subperiods"] = subperiod_signs(cfg, data, base, preds, regime)
    lc = cfg.get("loco", {})
    cycles = wf.load_policy_cycles(root / "governance" / "policy_cycles.yaml")
    loco = wf.leave_one_cycle_out(wdata, "rx12", base, preds, hm, rule, cycles=cycles, drop=lc.get("drop", "window"),
                                  embargo_days=emb, target_end=tend, cw_lags=cwl, feature_fn=fn)
    loco_p = loco_cw_size_checks(cfg, mde, sample, real, rule, emb, tend, cycles, lc.get("drop", "window"),
                                 loco.table, alpha)
    m["loco"] = loco_table(cfg, loco.table, preds, alpha, loco_p)
    if cfg.get("threshold", {}).get("kind") == "C2":
        m["unweighted_mechanism"] = _unweighted(data, base, cfg, rule, emb, cwl, fn, regime, fwd, aux, use_cp, tend)

    # 9. threshold, Holm --------------------------------------------------------------------------------------------
    if m["confirmatory"] and not (m.get("preconditions") or {}).get("binding_all_pass"):
        raise PreconditionFailed("refusing to report pass or fail: a card precondition is not met")
    m["threshold"], own_p = evaluate_threshold(cfg, m, alpha)
    fam = registry_family_pvalues(root, cfg["hypothesis_id"], own_p, exclude_run=run_dir)
    adj = inf.holm(fam["pvalues"])
    own_adj = float(adj[fam["ids"].index(cfg["hypothesis_id"])])
    m["holm"] = {"pvalue_definition": cfg.get("holm", {}).get("pvalue", "iut_max"), "own_family_p": own_p,
                 "family": fam, "adjusted": dict(zip(fam["ids"], adj)), "own_adjusted_p": own_adj,
                 "provisional": not fam["complete"]}
    hold = own_adj < alpha
    m["threshold"]["clauses"]["holm"] = {"pass": bool(hold) if m["confirmatory"] else None,
                                         "value": own_adj, "rule": f"Holm-adjusted family p < {alpha} across "
                                         "hypotheses/registry.csv (missing results enter as p = 1)"}
    clauses = m["threshold"]["clauses"]
    m["threshold"]["pass"] = bool(all(c["pass"] for c in clauses.values() if c["pass"] is not None))
    m["promotion_gate_spec7"] = promotion_gate(cfg, m)
    m["status"] = "completed"

    # 10. outputs --------------------------------------------------------------------------------------------------
    pred = res.predictions.join(data[[regime] + preds], how="left")
    pred.to_parquet(run_dir / "predictions.parquet")
    data.astype({c: str for c in data.columns if data[c].dtype == object}).to_parquet(run_dir / "features.parquet")
    _write_json(run_dir / "metrics.json", m)
    log.info("threshold pass: %s", m["threshold"]["pass"])
    return m


# ---------------------------------------------------------------------------------------------------------------
# pieces of the experiment
# ---------------------------------------------------------------------------------------------------------------
def target_ends(dates: pd.DatetimeIndex, horizon_months: int) -> pd.Series:
    """Realization date of the target opened at each decision date: the decision date horizon_months later on the
    decision calendar (the date at which rx12's one-year yield is read; src/features/curve.targets). From dates only."""
    from src.features.calendar import shift_decision_date
    idx = pd.DatetimeIndex(dates)
    return pd.Series(pd.DatetimeIndex([shift_decision_date(d, horizon_months) for d in idx]), index=idx)


def _family_size(root: Path, own_id: str) -> int:
    reg = root / "hypotheses" / "registry.csv"
    ids = list(pd.read_csv(reg)["id"]) if reg.exists() else [own_id]
    return len(set(ids) | {own_id})


def _r2_on(y: np.ndarray, X: np.ndarray) -> float:
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    y, X = y[ok], X[ok]
    if len(y) <= X.shape[1] + 1 or np.var(y) == 0:
        return float("nan")
    _, u = _ols(y, np.column_stack([np.ones(len(y)), X]))
    return float(1.0 - np.var(u) / np.var(y))


def compute_mde(cfg, sample, real, wfd, preds, base, regime, root: Path = ROOT) -> dict:
    """Minimum detectable effect of the walk-forward test for the design fixed from dates (no target values).

    The simulated design takes the realized origins, the first scored origin and every training-window size from
    design_from_dates (the walk-forward's own embargo rule), the horizon in origin periods and the Clark-West lags from
    the config, the predictor and baseline persistence from the features, the R-squared of the predictor term on the
    baseline features (the recursive CP factor is represented by its forward-rate inputs, which can only raise that
    R-squared) and one zero-effect extra predictor per further predictor term. alpha is the config alpha divided by
    the size of the Holm family (hypotheses/registry.csv): Holm's first, strictest step.
    """
    from src.evaluation import inference as inf
    mc = cfg.get("mde", {})
    rows = sample.loc[real.reindex(sample.index).fillna(False).to_numpy()]
    if wfd.get("first_test") is None:
        return {"status": "not computed: no forecast origin in the realizable sample", "mde_population_r2": None,
                "detectable": False}
    base_term = mc.get("predictor_base", preds[0])
    x = rows[base_term].to_numpy(dtype=float)
    mask = mc.get("active_mask_from_regime", False)
    active = (1.0 - rows[regime].to_numpy(dtype=float)) if mask else None
    xm = x * active if mask else x
    b_ar = [a for a in (_ar1(rows[c].to_numpy(dtype=float)) for c in base if c in rows.columns) if np.isfinite(a)]
    cpc = cfg.get("features", {}).get("cp", {})
    bcols = [c for c in base if c != "cp"] + (list(cpc.get("fwd", ["f1", "f2", "f3", "f4", "f5"])) if "cp" in base
                                               else [])
    bcols = [c for c in bcols if c in rows.columns]
    r2b = _r2_on(xm, rows[bcols].to_numpy(dtype=float)) if bcols else 0.0
    r2b = float(np.clip(r2b, 0.0, 0.95)) if np.isfinite(r2b) else 0.0
    fam = _family_size(root, cfg["hypothesis_id"])
    alpha_cfg = float(mc.get("alpha", 0.05))
    design = {"n_origins": int(wfd["n_origins"]), "first_test": int(wfd["first_test"]),
              "train_sizes": wfd["train_sizes"],
              "horizon": int(cfg.get("target", {}).get("horizon_periods", 4)),
              "predictor_ar1": float(np.clip(_ar1(x), -0.99, 0.99)), "n_baseline": len(base),
              "baseline_ar1": float(np.clip(np.median(b_ar), -0.99, 0.99)) if b_ar else 0.0,
              "baseline_r2": r2b if len(base) else 0.0, "n_extra_predictors": max(len(preds) - 1, 0),
              "cw_lags": int(cfg.get("walk_forward", {}).get("cw_lags", 6)),
              "innov_corr": float(mc.get("innov_corr", 0.0)),
              "active_mask": tuple(active.tolist()) if mask else None, "require_positive_oos_r2": True}
    out = inf.min_detectable_oos_r2_by_simulation(design, power=float(mc.get("power", 0.8)),
                                                  alpha=alpha_cfg / fam,
                                                  n_sims=int(mc.get("n_sims", 2000)), seed=int(cfg.get("seed", 0)))
    out["predictor_term_simulated"] = base_term
    out["alpha_config"] = alpha_cfg
    out["holm_family_size"] = fam
    out["alpha_rule"] = "config alpha / Holm family size (Holm's first step, the strictest level one hypothesis faces)"
    out["baseline_r2_columns"] = bcols
    out["first_origin"] = wfd["first_origin"]
    out["note"] = ("design from dates and features only: realized origins, first scored origin and every training "
                   "window from src.models.walkforward.design_from_dates (embargo_days and decision-calendar target "
                   "ends as in the walk-forward); predictor AR(1) at the decision-date frequency; baseline terms "
                   "simulated as AR(1) with the median persistence of the real baseline columns, the first one "
                   "correlated with the predictor term to match baseline_r2")
    return out


def clark_west_size_check(cfg: dict, mde: dict, res, alpha: float) -> dict:
    """Registered one-sided normal Clark-West p next to the p against this design's simulated null (same design,
    seed and number of simulations as the MDE). The threshold uses p_conservative = the larger of the two, so a
    finite-sample over-rejection of the normal test cannot make the clause anti-conservative."""
    from src.evaluation import inference as inf
    cw = res.clark_west
    if not mde.get("design"):
        return {"status": "not computed: no simulated design", "p_normal": cw["p_value"],
                "p_conservative": cw["p_value"]}
    null = inf.cw_null_t(mde["design"], int(cfg.get("mde", {}).get("n_sims", 2000)), int(cfg.get("seed", 0)))
    out = inf.size_adjusted_cw_p(cw["t_stat"], null, alpha)
    out["status"] = "ok"
    out["scored_forecasts_match_design"] = bool(res.n_test == len(mde["design"].get("train_sizes") or ()))
    return out


def preconditions(cfg: dict, sample: pd.DataFrame, real: pd.Series, pit, root: Path,
                  tend: pd.Series | None = None) -> dict:
    from src.models.walkforward import count_nonoverlapping
    checks: dict = {}
    out = {"checks": checks}
    kinds = cfg.get("preconditions", {}).get("checks", [])
    if "decile_history_and_revisions" in kinds:
        from src.features.labor import D1, MED
        from src.ingestion.bls_cps_earnings import configured_windows, first_print_gate
        from src.ingestion.common import source_settings
        starts = {s: (pit.rows(s)["obs_date"].min() if pit.has(s) else None) for s in (D1, MED)}
        rep_p = root / DECILE_REPORT
        rep = json.loads(rep_p.read_text()) if rep_p.exists() else {}
        fpc = rep.get("first_print_check", {})
        revs = int(sum((pit.rows(s)["available_at_rule"] == "observed_revision").sum() for s in (D1, MED)
                       if pit.has(s)))
        # director decisions 12 and 16: the gate re-verifies every documented-revision flag from the current
        # sources.yaml and the MANIFEST-listed pages under root (audit wave4_live_ingestion finding 1)
        settings = source_settings(DECILE_SOURCE)
        gate_ok, gate_why = first_print_gate(fpc, settings, root)
        store_chk = report_store_match(rep, pit.store) if rep else {"status": "fail", "reason": "no ingest report"}
        rows_chk = first_print_rows_match(fpc, pit.store)
        checks["decile_history_start"] = {"status": "pass" if all(starts.values()) else "fail",
                                          "history_start": starts, "resolved_ids": rep.get("resolved_series")}
        checks[FIRST_PRINT_CHECK] = {
            "status": "pass" if gate_ok and store_chk["status"] == "pass" and rows_chk["status"] == "pass"
            else "unverified",
            "gate": gate_why, "report_store_match": store_chk, "store_first_print_rows": rows_chk,
            "documented_windows_current_sources_yaml": configured_windows(settings.get("first_print_check")),
            "first_print_check": fpc, "snapshot_revisions_observed": revs,
            "ingest_report": str(rep_p.relative_to(root)) if rep_p.exists() else None,
            "ingest_report_sha256": _sha_file(rep_p) if rep_p.exists() else None}
    if "ce_documented_origins" in kinds:
        n_min = int(cfg.get("preconditions", {}).get("ce_min_nonoverlapping", 10))
        ok = sample["ce_documented"].fillna(False).astype(bool) & sample["q_CE"].notna() & real.reindex(
            sample.index).fillna(False)
        n = count_nonoverlapping(sample.index[ok.to_numpy()], 12, target_end=tend)
        checks["ce_documented_origins"] = {"status": "pass" if n >= n_min else "fail_downgrade",
                                           "n_nonoverlapping_documented": n, "required": n_min,
                                           "first_documented_origin": sample.index[ok.to_numpy()].min()
                                           if ok.any() else None}
        if n < n_min:
            checks["ce_documented_origins"]["reading"] = (
                "CE quintile tables with documented release dates give fewer non-overlapping origins than required; "
                "card C2 downgrades the test to exploratory before any target data load")
    return out


def _curve_contract(pit) -> dict:
    from src.features import curve
    p = pd.DataFrame({k: pit.final(f"GSW_{k}") for k in curve.PARAMS})
    y = pd.DataFrame({n: pit.final(f"GSW_SVENY{n:02d}") for n in (1, 2, 5)})
    return curve.check_svensson(p, y)


def effective_sample(data: pd.DataFrame, regime: str, root: Path, tend: pd.Series | None = None) -> dict:
    from src.models.walkforward import count_nonoverlapping, load_policy_cycles
    r = data.index[data["rx12"].notna().to_numpy()]
    r0 = data.index[(data["rx12"].notna() & (data[regime] == 0)).to_numpy()]
    cycles = load_policy_cycles(root / "governance" / "policy_cycles.yaml")
    covered = [c["name"] for c in cycles if ((r >= c["start"]) & (r <= c["end"])).any()]
    return {"n_realized_origins": len(r), "T_over_h": len(r) / 4.0,
            "n_nonoverlapping": count_nonoverlapping(r, 12, target_end=tend),
            "n_nonoverlapping_regime0": count_nonoverlapping(r0, 12, target_end=tend), "n_regime0_origins": len(r0),
            "policy_cycles_covered": covered, "n_policy_cycles_covered": len(covered)}


def _mean_with_nw(y: np.ndarray, lags: int) -> dict:
    from src.evaluation import inference as inf
    y = y[np.isfinite(y)]
    if len(y) < 3:
        return {"mean": None}
    X = np.ones((len(y), 1))
    mu = float(y.mean())
    se = float(np.sqrt(inf.newey_west_cov(X, y - mu, lags)[0, 0]))
    return {"mean": mu, "nw_se": se, "nw_lags": lags, "n": len(y),
            "note": "unconditional mean of rx12 over realized development origins: premium, not mispricing"}


REGISTERED_METHODS = ("newey_west", "hodrick_1b", "nonoverlap_january")
HODRICK_1B = {"dependent_variable": "r1q", "null_resid": "demean"}   # read by interpretation_record


def persistence_spec(xcol: str, ivx_horizon: int) -> dict:
    """Stambaugh and IVX specification used by _persistence (and quoted by interpretation_record): each regresses its
    dependent variable on the term column alone, no controls."""
    return {"stambaugh": {"dependent_variable": "rx12", "regressors": [xcol], "controls": []},
            "ivx": {"dependent_variable": "r1q", "regressors": [xcol], "controls": [],
                    "horizon_periods": int(ivx_horizon)}}


def coefficient_inference(cfg, data, base, preds, regime, alpha, tend: pd.Series | None = None) -> dict:
    from src.evaluation import inference as inf
    ic = cfg.get("inference", {})
    nw_lags = int(ic.get("nw_lags", 6))
    h = int(cfg.get("target", {}).get("horizon_periods", 4))
    names = ["const"] + base + preds
    ins = data.dropna(subset=["rx12"] + base + preds)
    y = ins["rx12"].to_numpy(dtype=float)
    X = np.column_stack([np.ones(len(ins))] + [ins[c].to_numpy(dtype=float) for c in base + preds])
    beta, u = _ols(y, X)
    cov_nw = inf.newey_west_cov(X, u, nw_lags)
    out = {"n": len(ins), "names": names, "ols_beta": dict(zip(names, beta)), "nw_lags": nw_lags}
    terms = _sign_terms(cfg, preds)
    methods = {}
    methods["newey_west"] = {"beta": beta, "cov": cov_nw, "dof": None}
    # Hodrick 1B on r1q over the contiguous block of complete rows with realized r1q
    hy = HODRICK_1B["dependent_variable"]
    blk = data.dropna(subset=base + preds + [hy])
    hod = {"status": "not computed"}
    if len(blk) > len(names) + h and _contiguous(blk.index) and blk[hy].notna().all():
        Xb = np.column_stack([np.ones(len(blk))] + [blk[c].to_numpy(dtype=float) for c in base + preds])
        hr = inf.hodrick_1b(Xb, blk[hy].to_numpy(dtype=float), h, null_resid=HODRICK_1B["null_resid"])
        methods["hodrick_1b"] = {"beta": hr["beta"], "cov": hr["cov"], "dof": None}
        hod = {"status": "ok", "n": hr["n"], "first": blk.index.min(), "last": blk.index.max(),
               "null_resid": hr["null_resid"], "dependent_variable": hy, "regressors": names,
               "note": "target = 4-quarter sum of r1q (see src/features/curve.py for its relation to rx12); "
                       "null_resid 'demean' is the joint null that nothing predicts (Hodrick 1992); the sign test "
                       "never decides on Hodrick 1B alone (largest p across methods)"}
    elif len(blk):
        hod = {"status": "not computed: rows not contiguous or too few", "n_rows": len(blk)}
    out["hodrick_1b"] = hod
    try:
        no = inf.nonoverlap_ols(y, X, ins.index, month=int(ic.get("nonoverlap_month", 1)),
                                horizon_months=int(cfg.get("target", {}).get("horizon_months", 12)), target_end=tend)
        methods["nonoverlap_january"] = {"beta": no["beta"], "cov": no["cov"], "dof": no["dof"]}
        out["nonoverlap_january"] = {"status": "ok", "n": no["n"], "dof": no["dof"], "month": no["month"]}
    except ValueError as exc:
        out["nonoverlap_january"] = {"status": f"not computed: {exc}"}
    # persistence, Stambaugh and IVX on the contiguous block
    pers = _persistence(cfg, data, blk if len(blk) else data, preds, regime, terms, alpha)
    out["persistence"] = pers
    use_ivx = bool(pers.get("required") or pers.get("ivx_always"))
    # per sign term: estimate, se, t and one-sided p in the registered direction, per method; the most conservative
    # inference is the largest one-sided p, each p from its own reference distribution (Student t for the
    # non-overlapping regression, normal for Newey-West and Hodrick 1B, the conservative directional IVX p); a
    # registered method that could not be computed enters with p = 1
    out["terms"] = {}
    for tname, spec in terms.items():
        idx = [names.index(c) for c in spec["columns"]]
        sgn = 1.0 if spec["direction"] == "positive" else -1.0
        per = {}
        for meth, d in methods.items():
            est, se = _combo(np.asarray(d["beta"]), np.asarray(d["cov"]), idx)
            t = sgn * est / se if se > 0 else float("nan")
            per[meth] = {"estimate": est, "se": se, "t_registered_direction": t,
                         "p_one_sided": _p_one_sided(t, d["dof"]),
                         "reference": f"Student t, {d['dof']} dof" if d["dof"] else "standard normal"}
        pvals = {k: (per[k]["p_one_sided"] if k in per else float("nan")) for k in REGISTERED_METHODS}
        if use_ivx:
            iv = ((pers.get("by_term") or {}).get(tname) or {}).get("ivx") or {}
            key = "p_sign_positive" if spec["direction"] == "positive" else "p_sign_negative"
            pvals["ivx"] = iv.get(key, float("nan"))
        mc_name, mc_p = inf.most_conservative(pvals)
        out["terms"][tname] = {"columns": spec["columns"], "direction": spec["direction"],
                               "test": spec.get("test", "significance"), "methods": per,
                               "most_conservative": {
                                   "method": mc_name, "p_one_sided": mc_p,
                                   "t_normal_equivalent": inf.normal_equivalent_t(mc_p),
                                   "t_method": per.get(mc_name, {}).get("t_registered_direction", float("nan")),
                                   "p_by_method": pvals,
                                   "missing_methods": [k for k, v in pvals.items() if not np.isfinite(v)],
                                   "rule": "largest one-sided p across the registered methods"
                                           + (" and IVX" if use_ivx else "")
                                           + " (missing p = 1); t_normal_equivalent = Phi^-1(1 - p)"}}
    return out


def _sign_terms(cfg, preds) -> dict:
    st = cfg.get("sign_terms")
    if st:
        return st
    return {preds[0]: {"columns": [preds[0]], "direction": "positive"}}


def _persistence(cfg, data, blk, preds, regime, terms, alpha) -> dict:
    from src.evaluation import inference as inf
    ic = cfg.get("inference", {})
    h = int(cfg.get("target", {}).get("horizon_periods", 4))
    base_term = cfg.get("persistence_variable", preds[0])
    ar = _ar1(blk[base_term].to_numpy(dtype=float)) if base_term in blk else float("nan")
    out = {"variable": base_term, "ar1": ar, "threshold": float(ic.get("ar1_threshold", 0.9)),
           "required": bool(np.isfinite(ar) and ar > float(ic.get("ar1_threshold", 0.9)))}
    out["ivx_always"] = bool(ic.get("ivx_always", False))
    res = {}
    if "r1q" not in blk or blk["r1q"].isna().all() or not _contiguous(blk.index):
        out["status"] = "not computed: no contiguous one-period return series"
        return out
    for tname, spec in terms.items():
        xcol = spec.get("ivx_column", spec["columns"][0] if len(spec["columns"]) == 1 else None)
        if xcol is None or xcol not in blk:
            continue
        x = blk[xcol].to_numpy(dtype=float)
        spec = persistence_spec(xcol, int(ic.get("ivx_horizon_periods", h)))
        r = {}
        try:
            yv = blk[spec["stambaugh"]["dependent_variable"]].to_numpy(dtype=float)
            r["stambaugh"] = {k: v for k, v in inf.stambaugh_bias_correction(yv, x, h).items() if k != "phi"}
        except ValueError as exc:
            r["stambaugh"] = {"status": f"not computed: {exc}"}
        try:
            r["ivx"] = inf.ivx_wald(blk[spec["ivx"]["dependent_variable"]].to_numpy(dtype=float), x,
                                    spec["ivx"]["horizon_periods"])
        except ValueError as exc:
            r["ivx"] = {"status": f"not computed: {exc}"}
        r["x_column"] = xcol
        r["specification"] = spec
        res[tname] = r
    out["by_term"] = res
    out["status"] = "ok"
    return out


def subperiod_signs(cfg, data, base, preds, regime) -> list[dict]:
    sp = cfg.get("subperiods") or []
    term = cfg.get("subperiod_term", preds[0])
    base_x = [c for c in base if c != regime]
    rows = []
    for p in sp:
        d = data[(data.index >= pd.Timestamp(p["start"])) & (data.index <= pd.Timestamp(p["end"]))
                 & (data[regime] == 0)].dropna(subset=["rx12", term] + base_x)
        rec = {"name": p["name"], "start": p["start"], "end": p["end"], "n_regime0": len(d)}
        cols = None
        if len(d) > len(base_x) + 3:
            cols, rec["spec"] = base_x + [term], "baseline + term"
        elif len(d) >= 3:
            cols, rec["spec"] = [term], "term only (too few dates for the baseline)"
        if cols is None or np.nanstd(d[term].to_numpy(dtype=float)) == 0:
            rec.update({"has_data": False, "beta": None})
        else:
            X = np.column_stack([np.ones(len(d))] + [d[c].to_numpy(dtype=float) for c in cols])
            b, _ = _ols(d["rx12"].to_numpy(dtype=float), X)
            rec.update({"has_data": True, "beta": float(b[-1]), "positive": bool(b[-1] > 0)})
        rows.append(rec)
    return rows


def loco_cw_size_checks(cfg, mde, sample, real, rule, emb, tend, cycles, drop, table, alpha) -> dict:
    """Per deleted cycle: the Clark-West p against the simulated null of the reduced design: the MDE's dates-based
    design with that cycle's origins excluded (they keep their place in time, so the gap is not treated as adjacent
    periods). Returns {cycle: size_adjusted_cw_p result}; p_conservative is NaN where the null cannot be simulated."""
    from src.evaluation import inference as inf
    from src.models import walkforward as wf
    out = {}
    if not mde.get("design"):
        return out
    base = dict(mde["design"])
    hm = int(cfg.get("target", {}).get("horizon_months", 12))
    n_sims, seed = int(cfg.get("mde", {}).get("n_sims", 2000)), int(cfg.get("seed", 0))
    idx = sample.index
    ends = wf.target_end_dates(idx, hm, tend)
    for r in table.to_dict("records"):
        if r.get("status") != "ok":
            continue
        start, end = pd.Timestamp(r["start"]), pd.Timestamp(r["end"])
        if drop == "origin":
            gone = np.asarray((idx >= start) & (idx <= end))
        else:
            gone = np.asarray(idx <= end) & np.asarray(ends >= start)
        try:
            des = wf.design_from_dates(sample, real, hm, rule, embargo_days=emb, target_end=tend,
                                       exclude=pd.Series(gone, index=idx))
            if des.get("first_test") is None:
                raise ValueError("no scored origin")
            if des["n_origins"] != base["n_origins"]:
                raise ValueError("origin grid differs from the MDE design")
            d = {**base, "first_test": des["first_test"], "train_sizes": des["train_sizes"],
                 "included": des["included"]}
            res = inf.size_adjusted_cw_p(r["cw_t"], inf.cw_null_t(d, n_sims, seed), alpha)
            res["status"] = "ok"
            res["first_origin_matches"] = bool(des["first_origin"] == r["first_origin"])
        except (ValueError, KeyError) as exc:
            res = {"status": f"not computed: {exc}", "p_conservative": float("nan")}
        out[r["cycle"]] = res
    return out


def loco_table(cfg, table: pd.DataFrame, preds, alpha, size_p: dict | None = None) -> dict:
    terms = _sign_terms(cfg, preds)
    rows = []
    for r in table.to_dict("records"):
        if size_p is not None and r.get("status") == "ok":
            chk = size_p.get(r["cycle"], {})
            r["cw_p_normal"] = r["cw_p"]
            r["cw_p_simulated_null"] = chk.get("p_simulated_null")
            r["cw_p"] = _p_max([r["cw_p"], chk.get("p_conservative")])
        ok = r["status"] == "ok" and np.isfinite(r["oos_r2"]) and r["oos_r2"] > 0 and r["cw_p"] < alpha
        for tname, spec in terms.items():
            est = sum(r.get(f"beta_{c}", np.nan) for c in spec["columns"])
            good = est > 0 if spec["direction"] == "positive" else est <= 0
            ok = ok and bool(np.isfinite(est) and good)
        r["survives"] = bool(ok)
        rows.append(r)
    return {"drop": cfg.get("loco", {}).get("drop", "window"), "rows": rows,
            "all_survive": bool(rows and all(r["survives"] for r in rows)),
            "rule": "each deletion keeps OOS R2 > 0, Clark-West p < alpha (p = max(normal p, p under the simulated "
                    "null of the reduced design); a deletion whose null cannot be simulated counts as p = 1) and every "
                    "registered sign "
                    "(full-sample OLS on the reduced data); a deletion that leaves no forecast counts as not surviving"}


def _unweighted(data, base, cfg, rule, emb, cwl, fn, regime, fwd, aux, use_cp, tend=None) -> dict:
    from src.models import walkforward as wf
    b0 = [c for c in base if c != "gap_x_K"]
    cols = list(dict.fromkeys(["rx12"] + base + [regime] + (fwd + aux if use_cp else [])))
    try:
        r = wf.walk_forward(data[cols], "rx12", b0, ["gap_x_K"], 12, rule, embargo_days=emb, target_end=tend,
                            cw_lags=cwl, feature_fn=fn)
        return {"restricted": b0, "added": ["gap_x_K"], "oos_r2": r.oos_r2, "clark_west": r.clark_west,
                "n_test": r.n_test,
                "reading": "if this passes and the q terms do not, report 'price squeeze matters, distribution "
                           "adds nothing' (card C2)"}
    except Exception as exc:
        return {"status": f"not computed: {exc}"}


def evaluate_threshold(cfg, m, alpha) -> tuple[dict, float]:
    kind = cfg.get("threshold", {}).get("kind")
    wfm, co = m["walk_forward"], m["coefficients"]
    cw_p = (wfm.get("clark_west_size_check") or {}).get("p_conservative", wfm["clark_west"]["p_value"])
    cl = {}
    cl["oos_r2_positive"] = {"pass": bool(wfm["oos_r2"] > 0), "value": wfm["oos_r2"], "rule": "OOS R2 > 0"}
    cl["clark_west"] = {"pass": bool(cw_p is not None and np.isfinite(cw_p) and cw_p < alpha), "value": cw_p,
                        "p_normal": wfm["clark_west"]["p_value"],
                        "rule": f"one-sided Clark-West p < {alpha}, p = max(normal p, p under the simulated null of "
                                "this design) (src.evaluation.inference.size_adjusted_cw_p)"}
    sign_ps = []
    pers = co.get("persistence", {})
    for tname, t in co["terms"].items():
        test = t.get("test", "significance")
        if test == "point_estimate":
            est = t["methods"]["newey_west"]["estimate"]
            good = est > 0 if t["direction"] == "positive" else est <= 0
            cl[f"sign_{tname}"] = {"pass": bool(good), "value": est,
                                   "rule": f"OLS point estimate of {'+'.join(t['columns'])} "
                                           f"{'> 0' if t['direction'] == 'positive' else '<= 0'}"}
            continue
        mc = t["most_conservative"]
        ps = [mc["p_one_sided"]]
        extra = {"most_conservative_method": mc["method"]}
        bt = (pers.get("by_term") or {}).get(tname, {})
        if pers.get("required") or pers.get("ivx_always"):
            extra["ivx_directional_p"] = mc["p_by_method"].get("ivx")
            if pers.get("required"):
                stb = bt.get("stambaugh", {})
                bc = stb.get("beta_corrected", float("nan"))
                extra["stambaugh_beta_corrected"] = bc
                ps.append(0.0 if (np.isfinite(bc) and (bc > 0) == (t["direction"] == "positive")) else 1.0)
        pmax = _p_max(ps)
        sign_ps.append(pmax)
        cl[f"sign_{tname}"] = {"pass": bool(pmax < alpha), "value": pmax, **extra,
                               "rule": f"{t['direction']} at one-sided {alpha}: largest one-sided p across Newey-West, "
                                       "Hodrick 1B, non-overlapping January" + (" and IVX (and Stambaugh-corrected "
                                       "sign)" if pers.get("required") or pers.get("ivx_always") else "")}
    if kind == "C1":
        sp = [s for s in m["subperiods"] if s.get("has_data")]
        cl["subperiod_signs"] = {"pass": bool(sp and all(s["positive"] for s in sp)),
                                 "value": {s["name"]: s["beta"] for s in sp},
                                 "rule": "point estimate > 0 on regime-0 dates of each subperiod that has data"}
        t = list(co["terms"].values())[0]["most_conservative"]["t_normal_equivalent"]
        tp = float(cfg["inference"].get("t_promotion", 3.0))
        cl["t_above_promotion"] = {"pass": bool(np.isfinite(t) and t > tp), "value": t,
                                   "rule": f"normal-equivalent t of the most conservative one-sided p > {tp} (spec "
                                           "promotion gate; never above any single method's t)"}
    cl["loco"] = {"pass": m["loco"]["all_survive"], "value": {r["cycle"]: r["survives"] for r in m["loco"]["rows"]},
                  "rule": m["loco"]["rule"]}
    own = [cw_p] + sign_ps
    own_p = _p_max(own) if cfg.get("holm", {}).get("pvalue", "iut_max") == "iut_max" else _p_max([cw_p])
    return {"kind": kind, "alpha": alpha, "clauses": cl}, own_p


def promotion_gate(cfg, m) -> dict:
    ts = {k: v["most_conservative"]["t_normal_equivalent"] for k, v in m["coefficients"]["terms"].items()
          if v.get("test", "significance") == "significance"}
    sp = [s for s in m["subperiods"] if s.get("has_data")]
    return {"t_above_3": {k: bool(np.isfinite(t) and t > 3.0) for k, t in ts.items()},
            "subperiod_signs_stable": bool(sp and all(s["positive"] for s in sp)),
            "deflated_sharpe": "not computed: no strategy returns before Gate 2",
            "note": "informational; the card's threshold clauses decide pass or fail"}


def availability_summary(store: pd.DataFrame, cfg) -> dict:
    """Per series: availability rules used, vintage mode, source, resolved IDs, and whether its values are revised
    values stored at the latest revision with first-release availability (sources.yaml vintage_limitation; director
    decision 4, audit finding 5)."""
    from src.ingestion.common import load_settings
    settings = load_settings()
    out = {}
    for (sid, rule), n in store.groupby(["series_id", "available_at_rule"]).size().items():
        out.setdefault(sid, {"rules": {}})["rules"][rule] = int(n)
    for sid, g in store.groupby("series_id"):
        out.setdefault(sid, {"rules": {}})
        out[sid]["vintage_mode"] = sorted(g["vintage_mode"].dropna().unique().tolist())
        out[sid]["source"] = sorted(g["source"].dropna().unique().tolist())
        out[sid]["source_series_id"] = sorted(g["source_series_id"].dropna().astype(str).unique().tolist())[:5]
        notes = [str((settings.get(src) or {}).get("vintage_limitation") or "").strip() for src in out[sid]["source"]]
        notes = [n for n in notes if n]
        out[sid]["revised_values_at_latest_vintage"] = bool(notes)
        if notes:
            out[sid]["vintage_limitation"] = notes[0] if len(notes) == 1 else notes
    return out


def limitations(avail: dict, store: pd.DataFrame | None = None, cfg: dict | None = None,
                fpc: dict | None = None) -> list[dict]:
    """Run-level limitations derived from the store (written into every metrics.json, so a model card cannot omit
    them): series whose revised values enter at the latest revision with first-release availability (sources.yaml
    vintage_limitation), series whose store rows carry vintage_mode latest_only (from the rows themselves,
    director decision 14), and, for a config that uses a decile-derived column, the decile quarters whose archived
    first print is followed by a revised value that enters only at the ingest time (decile_revision_limitations)."""
    out = []
    for sid, a in sorted(avail.items()):
        if a.get("revised_values_at_latest_vintage"):
            out.append({"series": sid, "source": a.get("source"), "kind": "revised_series_at_latest_vintage",
                        "limitation": a.get("vintage_limitation")})
        if any("latest_only" in str(m).split("+") for m in a.get("vintage_mode") or []):
            out.append({"series": sid, "source": a.get("source"), "kind": "latest_only_vintage",
                        "limitation": "store rows carry vintage_mode latest_only: values enter at the vintage of the "
                                      "fetch, with no archive of earlier vintages"})
    if store is not None and cfg is not None:
        out += decile_revision_limitations(store, cfg, fpc)
    return out


DECILE_COLUMNS = ("W", "W_1mC", "med_wage_g4")        # features computed from the first decile and the median
FIRST_PRINT_THEN_REVISED = "first_print_then_revised_at_ingest_time"


def decile_revision_limitations(store: pd.DataFrame, cfg: dict, fpc: dict | None = None) -> list[dict]:
    """Audit wave4_live_ingestion finding 3 (director decision 16), computed from the store rows and the ingest report:
    for each decile series, the quarters stored as an archived first print (available at its release date) followed
    by a revised value with available_at_rule observed_revision (available only from the ingest time). The revised
    values are not backdated to the release that documents the revision (current values may fold in later revisions,
    so backdating could add look-ahead); so at every decision date before the ingest time those quarters enter at the
    first print, on the pre-revision basis, while later quarters are on the revised basis. For each applied
    documented-revision window, the quarters whose year-earlier quarter lies in the window and which lie after it are
    listed: W_raw and med_wage_g4 there are four-quarter log changes across the two bases. Only for a config whose
    predictors or baseline use a decile-derived column (DECILE_COLUMNS)."""
    from src.features.labor import D1, MED
    uses = [c for c in list(cfg.get("predictors") or []) + list(cfg.get("baseline") or []) if c in DECILE_COLUMNS]
    if not uses or store is None or not len(store):
        return []
    windows = [w for w in (fpc or {}).get("documented_windows") or [] if w.get("applied")]
    out = []
    for sid in (D1, MED):
        r = store.loc[(store["source"] == DECILE_SOURCE) & (store["series_id"] == sid)]
        fp = r.loc[r["available_at_rule"] == "archived_first_print"]
        rev = r.loc[r["available_at_rule"] == "observed_revision"]
        qs = sorted(set(pd.to_datetime(fp["obs_date"])) & set(pd.to_datetime(rev["obs_date"])))
        if not qs:
            continue
        fpq = fp.loc[pd.to_datetime(fp["obs_date"]).isin(qs), "available_at"]
        rvq = rev.loc[pd.to_datetime(rev["obs_date"]).isin(qs), "available_at"]
        stored_q = set(pd.to_datetime(r["obs_date"]))
        wins, mixed = [], []
        for w in windows:
            lo, hi = pd.Timestamp(w["from"]), pd.Timestamp(w["through"])
            if not any(lo <= q <= hi for q in qs):
                continue
            wins.append({k: w.get(k) for k in ("from", "through", "release_key", "quote", "page", "page_sha256")})
            mixed += [q for q in sorted(stored_q) if q > hi and lo <= q - pd.DateOffset(months=12) <= hi]
        mixed = sorted(set(mixed))
        d = lambda t: str(pd.Timestamp(t).date())
        text = (f"{sid}: {len(qs)} quarters from {d(qs[0])} to {d(qs[-1])} enter as the archived first print from its "
                f"release date (available_at {pd.Timestamp(fpq.min())} to {pd.Timestamp(fpq.max())}) and as the "
                f"current, revised value only from {pd.Timestamp(rvq.min())} (the ingest time, rule observed_revision). ")
        for w in wins:
            text += (f"The revision is documented by the archived release {w['release_key']} for {w['from']} to "
                     f"{w['through']}: \"{w['quote']}\" The current values are not backdated to that release, since "
                     f"they may include later revisions (look-ahead). ")
        if mixed:
            text += (f"At every decision date before the ingest time the quarters {', '.join(d(q) for q in mixed)} are "
                     f"on the revised basis while their year-earlier quarters are first prints on the pre-revision "
                     f"basis, so {', '.join(uses)} for those quarters mix the two bases.")
        out.append({"series": sid, "source": [DECILE_SOURCE], "kind": FIRST_PRINT_THEN_REVISED, "columns": uses,
                    "quarters": [d(q) for q in qs],
                    "first_print_available_at": [pd.Timestamp(fpq.min()), pd.Timestamp(fpq.max())],
                    "revised_value_available_at": [pd.Timestamp(rvq.min()), pd.Timestamp(rvq.max())],
                    "documented_windows": wins, "mixed_basis_quarters": [d(q) for q in mixed],
                    "limitation": text.strip()})
    return out


# ---------------------------------------------------------------------------------------------------------------
# reproduction
# ---------------------------------------------------------------------------------------------------------------
def _configs_for(ident: str, root: Path) -> list[Path]:
    direct = root / "experiments" / ident / "config.yaml"
    if direct.exists():
        return [direct]
    out = []
    for p in sorted((root / "experiments").glob("*/config.yaml")):
        c = yaml.safe_load(p.read_text())
        if c.get("hypothesis_id") == ident:
            out.append(p)
    return out


def _compare(a: dict, b: dict) -> dict:
    def get(m, path):
        for k in path:
            if not isinstance(m, dict) or k not in m:
                return None
            m = m[k]
        return m
    paths = {"oos_r2": ["walk_forward", "oos_r2"], "cw_p": ["walk_forward", "clark_west", "p_value"]}
    for t in (get(a, ["coefficients", "terms"]) or {}):
        for meth in (get(a, ["coefficients", "terms", t, "methods"]) or {}):
            for q in ("estimate", "se"):
                paths[f"{t}.{meth}.{q}"] = ["coefficients", "terms", t, "methods", meth, q]
    out = {}
    for k, p in paths.items():
        x, y = get(a, p), get(b, p)
        d = None if (x is None or y is None) else float(y) - float(x)
        out[k] = {"recorded": x, "reproduced": y, "delta": d}
    return out


PRE_RUN_TESTS = ("tests/test_leakage.py", "tests/test_known_answer.py")
# Filled-in versions of the two protected placeholders (director decision 18); run strictly, a skip is a failure.
STRICT_PRE_RUN_TESTS = ("tests/test_known_answer_published.py", "tests/test_schema_contracts.py")


def strict_tests_ok(returncode: int, stdout: str) -> bool:
    """Decision 18: exit 0 and a final summary that reads exactly "N passed" (no skipped, xfailed, deselected,
    warnings-as-errors or errors); anything else refuses."""
    if returncode != 0 or "SKIPPED" in stdout:
        return False
    lines = [l.strip("= ").strip() for l in stdout.strip().splitlines() if l.strip()]
    return bool(lines) and re.fullmatch(r"\d+ passed(, \d+ warnings?)?( in [\d.]+s( \(\d+:\d\d:\d\d\))?)?", lines[-1]) is not None \
        and int(lines[-1].split()[0]) > 0


def reproduce(ident: str, fetch: bool = False, root: Path = ROOT, tol: float = 1e-9) -> int:
    from src.conductor.common import head_sha, tree_is_dirty
    from src.ingestion import registry
    from src.ingestion.common import Fetcher
    cfgs = _configs_for(ident, root)
    if not cfgs:
        print(f"no experiment config for {ident}", file=sys.stderr)
        return 2
    if tree_is_dirty():
        print("refusing to reproduce on a dirty git tree", file=sys.stderr)
        return 1
    status = 0
    for cp in cfgs:
        cfg = yaml.safe_load(cp.read_text())
        h = _cfg_hash(cfg)
        recorded = None
        for mf in sorted((cp.parent / "runs").glob("*/metrics.json")):
            mm = json.loads(mf.read_text())
            if mm.get("config_sha256") == h and mm.get("status") in OK_STATUSES:
                recorded = (mf.parent, mm)
        if recorded is None:
            print(f"{cp}: no counted run with this config hash; run python -m src.run first", file=sys.stderr)
            status = 1
            continue
        out = cp.parent / "reproductions" / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        out.mkdir(parents=True)
        sources = cfg.get("sources", [])
        if fetch:
            f = Fetcher()
            for s in sources:
                registry.get(s, fetcher=f).fetch()
        store_file = root / "data" / "store" / f"reproduce_{cp.parent.name}_{out.name}.parquet"   # gitignored
        rows = registry.rebuild_store(sources, root=root, store_file=store_file)
        store = pd.read_parquet(store_file)
        meta = {"reproduction_of": str(recorded[0].relative_to(root)), "config": cfg, "config_sha256": h,
                "git_sha": head_sha(), "store_rows": rows, "fetched": fetch,
                "store_file": str(store_file.relative_to(root)), "store_sha256": _sha_file(store_file),
                "recorded_store_sha256": json.loads((recorded[0] / "run_meta.json").read_text()).get(
                    "inputs_sha256", {}).get(cfg.get("store")) if (recorded[0] / "run_meta.json").exists() else None}
        _write_json(out / "reproduction_meta.json", meta)
        mm = run_experiment(cfg, out, root, store=store, trial_number=None)
        if mm.get("status") != recorded[1].get("status"):
            print(f"{cp}: reproduction status {mm.get('status')} differs from the recorded {recorded[1].get('status')}",
                  file=sys.stderr)
            status = 1
        cmp = _compare(recorded[1], mm)
        worst = max((abs(v["delta"]) for v in cmp.values() if v["delta"] is not None), default=0.0)
        _write_json(out / "comparison.json", {"max_abs_delta": worst, "tolerance": tol, "deltas": cmp})
        print(json.dumps({"config": str(cp.relative_to(root)), "reproduction": str(out.relative_to(root)),
                          "max_abs_delta": worst}))
        if worst > tol:
            status = 1
    return status


# ---------------------------------------------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------------------------------------------
def record_uncounted(cfg: dict, out: Path, ctx: dict | None, extra: dict, tb: str | None) -> Path:
    """Record a stop before the trial counter moved (precondition not met, card downgrade, or an error in steps 1 to
    4) under experiments/<id>/precondition_checks/<timestamp>/: preconditions.json, metrics.json (trial_counted
    false, trial_number null, no threshold) and log.txt. Nothing here is a result."""
    out.mkdir(parents=True, exist_ok=False)
    m = dict(ctx["m"]) if ctx else {"experiment_id": cfg.get("experiment_id"), "hypothesis_id": cfg.get("hypothesis_id"),
                                    "confirmatory": bool(cfg.get("confirmatory")), "config_sha256": _cfg_hash(cfg)}
    m.update(extra)
    m["trial_number"] = None
    m["trial_counted"] = False
    if ctx:
        _write_json(out / "preconditions.json", ctx["pre"])
    _write_json(out / "metrics.json", m)
    with open(out / "log.txt", "w") as f:
        f.writelines(ln + "\n" for ln in (ctx or {}).get("log_lines", []))
        if tb:
            f.write(tb)
    return out


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--reproduce":
        if len(argv) < 2:
            print("usage: python -m src.run --reproduce <experiment id | hypothesis id> [--fetch]", file=sys.stderr)
            return 2
        return reproduce(argv[1], fetch="--fetch" in argv[2:])
    if len(argv) != 1:
        print("usage: python -m src.run experiments/<id>/config.yaml", file=sys.stderr)
        return 2
    from src.conductor.common import head_sha, load_state, save_state, tree_is_dirty
    if tree_is_dirty():
        print("refusing to run on a dirty git tree", file=sys.stderr)
        return 1
    cfg_path = ROOT / argv[0]
    cfg = yaml.safe_load(cfg_path.read_text())
    problems = preflight(cfg)
    if problems:
        print("preflight refused (no trial counted): " + "; ".join(problems), file=sys.stderr)
        return 1
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", *PRE_RUN_TESTS], cwd=ROOT)
    if tests.returncode != 0:
        print("leakage or known-answer tests failed; run not recorded", file=sys.stderr)
        return 1
    # director decision 18: the filled-in published-value and schema-contract tests may not skip
    env = {k: v for k, v in os.environ.items() if k != "PYTEST_ADDOPTS"}
    strict = subprocess.run([sys.executable, "-m", "pytest", "-rs", "-o", "addopts=", *STRICT_PRE_RUN_TESTS],
                            cwd=ROOT, capture_output=True, text=True, env=env)
    if not strict_tests_ok(strict.returncode, strict.stdout):
        print(strict.stdout[-4000:], file=sys.stderr)
        print("published known-answer or schema-contract tests failed or skipped; run not recorded", file=sys.stderr)
        return 1
    # steps 1 to 4 (features, preconditions, design, MDE; no target value) run before the trial counter moves
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    try:
        ctx = prepare(cfg, ROOT)
    except Exception as exc:
        rec = record_uncounted(cfg, cfg_path.parent / "precondition_checks" / stamp, None,
                               {"status": "failed_before_count", "error": f"{type(exc).__name__}: {exc}"},
                               traceback.format_exc())
        print(f"stopped before any target value; no trial counted: {rec.relative_to(ROOT)}: "
              f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    if ctx["stop"] is not None:
        rec = record_uncounted(cfg, cfg_path.parent / "precondition_checks" / stamp, ctx, {}, None)
        print(json.dumps({"precondition_record": str(rec.relative_to(ROOT)), "status": ctx["stop"],
                          "trial_counted": False}))
        return 0 if ctx["stop"] == "downgraded_exploratory" else 1
    run_dir = cfg_path.parent / "runs" / stamp
    run_dir.mkdir(parents=True)
    state = load_state()
    state["trial_count"] = int(state.get("trial_count", 0)) + 1
    save_state(state)
    inputs = {p: _sha_file(ROOT / p) for p in cfg.get("inputs", [])}
    lock = ROOT / "uv.lock"
    meta = {"config": cfg, "git_sha": head_sha(), "lockfile_sha256": _sha_file(lock) if lock.exists() else None,
            "seed": cfg.get("seed"), "inputs_sha256": inputs, "trial_number": state["trial_count"],
            "config_sha256": _cfg_hash(cfg)}
    _write_json(run_dir / "run_meta.json", meta)
    try:
        metrics = run_experiment(cfg, run_dir, ROOT, trial_number=state["trial_count"], prepared=ctx)
    except Exception as exc:
        failure = {"experiment_id": cfg.get("experiment_id"), "hypothesis_id": cfg.get("hypothesis_id"),
                   "confirmatory": bool(cfg.get("confirmatory")), "status": "failed",
                   "error": f"{type(exc).__name__}: {exc}", "trial_number": state["trial_count"],
                   "config_sha256": _cfg_hash(cfg)}
        _write_json(run_dir / "metrics.json", failure)
        with open(run_dir / "log.txt", "a") as f:
            f.write(traceback.format_exc())
        print(f"run failed and was kept: {run_dir}: {failure['error']}", file=sys.stderr)
        return 1
    print(json.dumps({"run_dir": str(run_dir.relative_to(ROOT)), "status": metrics["status"]}))
    return 0 if metrics["status"] in OK_STATUSES else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
