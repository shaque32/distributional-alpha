"""Re-derive SPEC_R4 section 3 corrections C1 to C10 by code (Wave R0) and write round4/facts/r3_corrections.json.

    python -m src.round4.corrections

Each item records the check performed, the values read and verified true/false. C11 is a Wave R1 data check and is
skipped. C3 includes the realised one-sided 95% upper bound for R3-state-01 computed from the stored coefficient and
z in round3/runs/R3-state-01/result.json. That is a replication from stored outputs, not a trial: no data is loaded,
the run code is not executed and nothing is appended to the ledger.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import yaml
from scipy import stats

from src.round4.common import git, head_sha, root, sha256_file, utc_now, write_json
from src.round4.power import realised_upper_bound

R3P = "round3/power/R3-state-01/stage_a_v2.json"
R3S = "round3/power/R3-state-01/sensitivity.json"
R3R = "round3/runs/R3-state-01/result.json"
AUDIT = "audit/round3_run_audit.md"


def _j(rt, rel):
    return json.loads((rt / rel).read_text())


def _line(rt, rel, n):
    lines = (rt / rel).read_text().splitlines()
    return lines[n - 1] if len(lines) >= n else ""


def _commit_time(rt, rev):
    return git(rt, "show", "-s", "--format=%cI", rev)


def _added_in(rt, rel):
    return git(rt, "log", "--format=%H %cI", "--diff-filter=A", "--", rel).splitlines()[-1].split()


def realised_bound_r3(rt: Path) -> dict:
    """Realised bound for R3-state-01 from stored outputs. The run stored one z: the normal-equivalent z of the
    LARGER one-sided p of the Driscoll-Kraay and non-overlapping tests (src/round3/panel_power.py coef_clause).
    With a wrong-signed coefficient the larger p belongs to the test with the larger |t|, and the audit reports DK
    z -1.22 and non-overlapping t -0.93, so the stored z is the Driscoll-Kraay z. SE = coef / z.
    Effect units: incremental R2 by the Frisch-Waugh identity used by run.py's in-sample incremental R2
    (R2_inc = b^2 * ||x_perp||^2 / ||y||^2), so R2 at a coefficient c equals in_sample_incremental_r2 * (c / b)^2."""
    r = _j(rt, R3R)
    p = _j(rt, R3P)
    b = r["coef_on_registered_sign_scale"]
    z = r["z_conservative"]
    se_dk = b / z
    k = r["in_sample_incremental_r2"] / b ** 2
    to_r2 = lambda c: k * max(c, 0.0) ** 2
    ses = {"driscoll_kraay_from_stored_z": se_dk}
    # The non-overlapping t is not in any committed output; the audit prose gives it to two digits. Reported as a
    # lower-provenance secondary row, clearly labelled.
    m = re.search(r"non-overlapping t (-?\d+\.\d+)", (rt / AUDIT).read_text())
    t_no_audit = float(m.group(1)) if m else None
    if t_no_audit:
        ses["non_overlapping_from_audit_prose_t"] = b / t_no_audit
    # non-overlapping regression: every 3rd period, Student t with n_periods/3 - k df; use normal for DK
    bounds = realised_upper_bound(b, ses, 0.95, to_effect=to_r2)
    n_no = r["n_periods"] // 3
    if t_no_audit:
        bnd_t = realised_upper_bound(b, {"non_overlapping_from_audit_prose_t": ses["non_overlapping_from_audit_prose_t"]},
                                     0.95, df=n_no - 5, to_effect=to_r2)
        bounds["non_overlapping_from_audit_prose_t"] = bnd_t["non_overlapping_from_audit_prose_t"]
        bounds["non_overlapping_from_audit_prose_t"]["df"] = n_no - 5
    mde = p["mde_incremental_population_r2"]
    plaus = p["plausible_oos_r2"]
    worst = max(v["upper_bound_effect"] for v in bounds.values())
    return {
        "status": "replication from stored outputs; not a trial; no data loaded; ledger unchanged",
        "inputs": {R3R: sha256_file(rt / R3R), R3P: sha256_file(rt / R3P)},
        "coef_registered_sign_scale": b, "z_stored": z, "z_stored_is": "Driscoll-Kraay (larger one-sided p)",
        "in_sample_incremental_r2": r["in_sample_incremental_r2"], "r2_per_coef_squared": k,
        "bounds": bounds,
        "effect_units": "incremental R2 (in-sample, Frisch-Waugh scaling of the stored in-sample incremental R2); "
                        "a bound at or below zero coefficient maps to 0",
        "non_overlapping_note": "non-overlapping SE is not stored in any committed output; the secondary row uses "
                                "the audit's prose t (2 significant digits) and is lower provenance",
        "design_mde_incremental_population_r2_upper_bound": mde, "plausible_oos_r2": plaus,
        "both_below_plausible": bool(worst < plaus and mde < plaus),
        "audit_in_memory_claim": "about 0.0001 to 0.0002 incremental R2 (audit finding 5)",
    }


def checks(rt: Path) -> dict:
    out = {}
    # C1 ----------------------------------------------------------------------------------------------------
    p = _j(rt, R3P)
    ap = p["at_plausible"]
    src = (rt / "src/round3/panel_power.py").read_text().splitlines()
    note_line = next((i + 1 for i, l in enumerate(src) if "plausible OOS R-squared above what the scanned grid" in l), None)
    # the MDE scan breaks at the first passing grid point and the plausible bisection is capped at that point
    brk = (any(l.strip() == "break" for l in src) and
           any("lo, hi = 0.0, curve[-1][\"r2_incremental_population\"]" in l for l in src))
    v = {"at_plausible.note": ap.get("note"), "at_plausible.r2_incremental_population": ap["r2_incremental_population"],
         "at_plausible.median_oos_r2": ap["median_oos_r2"], "plausible_oos_r2": p["plausible_oos_r2"],
         "power_at_plausible": p["power_at_plausible"], "note_line_in_panel_power.py": note_line,
         "scan_breaks_at_first_pass": brk}
    st2 = _j(rt, "round3/power/R3-state-02/stage_a_v2.json")
    v["R3-state-02.at_plausible_has_note"] = "note" in st2["at_plausible"]
    v["R3-state-02.power_at_plausible"] = st2["power_at_plausible"]
    v["R3-state-02.median_oos_r2_at_plausible"] = st2["at_plausible"]["median_oos_r2"]
    ok = (ap.get("note") is not None and ap["r2_incremental_population"] == 0.005 and ap["median_oos_r2"] < p["plausible_oos_r2"]
          and p["power_at_plausible"] == 0.975 and note_line is not None and brk
          and not v["R3-state-02.at_plausible_has_note"] and st2["power_at_plausible"] == 0.81)
    out["C1"] = {"check": "R3-state-01 power record: at_plausible carries the out-of-grid note, sits at population "
                          "0.005 with median OOS R2 below the plausible 0.01; the grid scan breaks at the first pass; "
                          "R3-state-02's point has no note", "values": v, "verified": bool(ok)}
    # C2 ----------------------------------------------------------------------------------------------------
    from src.round3.panel_power import GRID
    curve = {c["r2_incremental_population"]: c["power"] for c in p["curve"]}
    req = p["required_power"]
    v = {"mde": p["mde_incremental_population_r2"], "mde_on_grid": p["mde_incremental_population_r2"] in GRID,
         "power_at_0.0025": curve.get(0.0025), "required_power": req,
         "grid_neighbours": [g for g in GRID if g < 0.005][-1:]}
    ok = v["mde_on_grid"] and curve.get(0.0025) == 0.687 and curve.get(0.0025) < req and curve.get(0.005) >= req
    out["C2"] = {"check": "MDE is a grid point and the previous grid point fails: the true MDE lies in (0.0025, "
                          "0.005], so 0.005 is an upper bound", "values": v, "verified": bool(ok)}
    # C3 ----------------------------------------------------------------------------------------------------
    audit = (rt / AUDIT).read_text()
    text_ok = "0.0001-0.0002" in audit
    committed = git(rt, "ls-files", "round3").splitlines()
    has_bound = []
    for f in committed:
        if f.endswith(".json"):
            t = (rt / f).read_text()
            if re.search(r'"[^"]*(upper_bound|confidence_bound|realised_bound)[^"]*"', t):
                has_bound.append(f)
    rb = realised_bound_r3(rt)
    out["C3"] = {"check": "audit finding 5 states the in-memory bound; no committed Round 3 JSON output holds a "
                          "bound key; bound recomputed here from stored coefficient and z",
                 "values": {"audit_text_has_0.0001-0.0002": text_ok, "round3_json_with_bound_key": has_bound,
                            "realised_bound": rb},
                 "verified": bool(text_ok and not has_bound)}
    # C4 ----------------------------------------------------------------------------------------------------
    s = _j(rt, R3S)
    r = _j(rt, R3R)
    sens_c, sens_t = _added_in(rt, R3S)
    run_c, run_t = _added_in(rt, R3R)
    gate_c, gate_t = _added_in(rt, R3P)
    kws = {k: v.get("kw", {}) for k, v in s["rows"].items()}
    varied = sorted({k for kw in kws.values() for k in kw})
    v = {"sensitivity_n_sims": s["n_sims"], "scenarios": list(s["rows"]), "parameters_varied": varied,
         "tails_or_spanning_or_baseline_persistence_varied": any(k in varied for k in ("spanning", "baseline_ar1", "df", "shock")),
         "sensitivity_added_in_commit": [sens_c, sens_t], "run_added_in_commit": [run_c, run_t],
         "gate_record_added_in_commit": [gate_c, gate_t],
         "subperiod_coefs": r["subperiod_coefs"], "result_timestamp": r["timestamp"]}
    sub = list(r["subperiod_coefs"].values())
    ok = (s["n_sims"] == 300 and not v["tails_or_spanning_or_baseline_persistence_varied"] and sens_c == run_c
          and sens_c != gate_c and sub[1] < 0 < sub[0] and sub[2] > 0 and round(sub[1], 3) == -0.035)
    out["C4"] = {"check": "sensitivity.json has 300 draws, varies no tail/spanning/baseline-persistence parameter, "
                          "was first committed with the run result (not with the gate record); 2002-2011 subperiod "
                          "coefficient is the only negative one", "values": v, "verified": bool(ok)}
    # C5 ----------------------------------------------------------------------------------------------------
    rows = list(csv.DictReader(open(rt / "round3/power_log.tsv"), delimiter="\t"))
    v = {"gate_power": p["power_at_plausible"], "sens_registered_300": s["rows"]["registered"]["power_at_plausible"],
         "sens_fully_heteroskedastic_300": s["rows"]["fully_heteroskedastic"]["power_at_plausible"],
         "power_log_rows": [x["test_id"] + ":" + x["version"] for x in rows],
         "power_log_has_adversary_rows": any("advers" in json.dumps(x).lower() for x in rows),
         "card_adversary_reports_power_numbers": "power about 0.98 at 0.005" in (rt / "round3/reviews/card_adversary.md").read_text()}
    ok = (round(v["sens_fully_heteroskedastic_300"], 3) == 0.953 and p["power_at_plausible"] == 0.975
          and not v["power_log_has_adversary_rows"] and v["card_adversary_reports_power_numbers"])
    out["C5"] = {"check": "het assumption cost little after COVID exclusion (0.975 gate vs 0.953 fully "
                          "heteroskedastic at 300 draws); adversary power runs appear in its review but not in "
                          "round3/power_log.tsv", "values": v, "verified": bool(ok)}
    # C6 ----------------------------------------------------------------------------------------------------
    card = yaml.safe_load((rt / "round3/cards/R3-state-01.yaml").read_text())
    blob = json.dumps(card).lower()
    v = {"outcome": card["outcome"]["name"], "horizon_months": card["horizon_months"],
         "predictor": card["predictor"]["name"], "claim_level": card["claim_level"],
         "mentions_ai": bool(re.search(r"\bai\b|artificial intelligence", blob)),
         "market_stage": card.get("stage")}
    ok = (card["horizon_months"] == 3 and "unemployment" in card["outcome"]["name"] and not v["mentions_ai"]
          and "no market stage" in str(card.get("stage")))
    out["C6"] = {"check": "the tested concept is a 3-month relative state unemployment change on a sector-mix "
                          "predictor, claim level 3, no market stage, no AI content (adopted as a reporting rule)",
                 "values": v, "verified": bool(ok)}
    # C7 ----------------------------------------------------------------------------------------------------
    gs = _j(rt, "governance/state.json")
    led = list(csv.DictReader(open(rt / "round2/trial_ledger.csv")))
    cp = (rt / "reports/CHECKPOINT_R3.md").read_text()
    v = {"governance.trial_count": gs["trial_count"], "governance.current_wave": gs["current_wave"],
         "governance.holdout.locked": gs["holdout"]["locked"], "ledger_rows": len(led),
         "checkpoint_R3_generated_by": (re.search(r"generated by `([^`]+)`", cp) or [None, None])[1],
         "checkpoint_R3_trial_count_line": next((l for l in cp.splitlines() if "Trial count" in l), None),
         "reports_R4_checkpoints": sorted(p_.name for p_ in (rt / "reports" / "R4").glob("CHECKPOINT_*.md"))
         if (rt / "reports" / "R4").exists() else []}
    ok = (gs["trial_count"] == 4 and gs["current_wave"] == "6" and gs["holdout"]["locked"] is False and len(led) == 5
          and "round2" in str(v["checkpoint_R3_generated_by"]))
    out["C7"] = {"check": "governance/state.json is stale against the ledger; reports/CHECKPOINT_R3.md was "
                          "generated by the Round 2 checkpoint command", "values": v, "verified": bool(ok)}
    # C8 ----------------------------------------------------------------------------------------------------
    l121 = _line(rt, "src/round3/run.py", 121)
    l172 = _line(rt, "src/round3/ingest.py", 172)
    times = {"freeze_commit": _added_in(rt, "round3/decisions/G1_freeze.md"),
             "ingest_report_commit": _added_in(rt, "round3/data/ingest_outcomes.json"),
             "run_commit": _added_in(rt, R3R)}
    import datetime as dt
    ts = [dt.datetime.fromisoformat(times[k][1]) for k in ("freeze_commit", "ingest_report_commit", "run_commit")]
    v = {"run.py:121": l121.strip(), "ingest.py:172": l172.strip(), "commits": times,
         "seconds_freeze_to_ingest": (ts[1] - ts[0]).total_seconds(), "seconds_ingest_to_run_commit": (ts[2] - ts[1]).total_seconds()}
    ok = ("not in FREEZE.read_text()" in l121 and "OUTCOME_FLAG.exists()" in l172 and v["seconds_freeze_to_ingest"] < 60)
    out["C8"] = {"check": "run gate is a substring test on prose; ingest gate only checks a file exists; freeze and "
                          "outcome-ingest commits are seconds apart (client-set local times)", "values": v,
                 "verified": bool(ok)}
    # C9 ----------------------------------------------------------------------------------------------------
    keys = sorted(r)
    gi = (rt / ".gitignore").read_text().splitlines()
    want = ("lock", "seed", "input", "sha256")
    v = {"result_keys": keys, "keys_matching_lock_seed_input_hash": [k for k in keys if any(w in k.lower() for w in want)],
         "gitignore_raw": "data/raw/*" in gi, "gitignore_store": "data/store/*" in gi,
         "round3_store_present_locally": (rt / "data/store/round3").exists()}
    ok = not v["keys_matching_lock_seed_input_hash"] and v["gitignore_raw"] and v["gitignore_store"]
    out["C9"] = {"check": "result.json has no lockfile hash, seed or input hashes; raw data and stores are gitignored",
                 "values": v, "verified": bool(ok)}
    # C10 ---------------------------------------------------------------------------------------------------
    ap_ = yaml.safe_load((rt / "governance/approvers.yaml").read_text())
    approver_emails = {e for a in ap_["approvers"] for e in a.get("emails", [])}
    authors = git(rt, "log", "--format=%ae").splitlines()
    agent_runs = [c for c in git(rt, "log", "--format=%H %ae %s").splitlines() if "Round 3" in c]
    led_log = [l for l in (rt / "logs/ledger.csv").read_text().splitlines() if l.strip()]
    last = led_log[-1].split(",")[0]
    v = {"commits_by_approver_email": sum(a in approver_emails for a in authors), "commits_total": len(authors),
         "round3_commits_by_approver_email": sum(c.split()[1] in approver_emails for c in agent_runs),
         "shaque32_is_approver": any(a.get("github_login") == "shaque32" for a in ap_["approvers"]),
         "logs_ledger_last_row_utc": last}
    ok = v["shaque32_is_approver"] and v["round3_commits_by_approver_email"] > 0 and last.startswith("2026-12-15")
    out["C10"] = {"check": "agent commits authored with an approver email (shaque32, listed in approvers.yaml); "
                           "logs/ledger.csv ends on 2026-12-15", "values": v, "verified": bool(ok)}
    out["C11"] = {"check": "skipped: data check for Wave R1 (first-print archives)", "values": {}, "verified": None}
    return out


def main(argv=None) -> int:
    rt = root()
    items = checks(rt)
    res = {"written_utc": utc_now(), "commit": head_sha(rt), "spec": "SPEC_R4.md section 3",
           "generator": "python -m src.round4.corrections", "items": items,
           "all_verified_C1_C10": all(items[f"C{i}"]["verified"] for i in range(1, 11))}
    write_json(rt / "round4" / "facts" / "r3_corrections.json", res)
    print(json.dumps({k: v["verified"] for k, v in items.items()}))
    print(json.dumps(items["C3"]["values"]["realised_bound"]["bounds"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
