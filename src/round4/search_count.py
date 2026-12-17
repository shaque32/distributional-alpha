"""Gate 0 facts (SPEC_R4 s5.4): cumulative search by round, counted by code.

    python -m src.round4.search_count      # writes round4/facts/search_count.json

Cards written: card files (Round 1 hypotheses/H-*.yaml, plus archived earlier versions reported separately; Round 2
round2/cards/*.yaml; Round 3 round3/cards/*.yaml; Round 4 round4/cards/*.yaml). Power tests run: rows of each
round's power_log.tsv, power record files, and Round 1 experiment MDE files. Trials: ledger rows by round. Also the
number of distinct card tests that reached any power gate, for the deflated Sharpe trial count.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from src.round4.common import head_sha, root, utc_now, write_json
from src.round4.state import read_ledger


def _files(rt: Path, pattern: str) -> list[str]:
    return sorted(str(p.relative_to(rt)) for p in rt.glob(pattern) if p.is_file())


def _tsv_rows(p: Path) -> list[list[str]]:
    if not p.exists():
        return []
    rows = [r for r in csv.reader(open(p), delimiter="\t") if r and any(c.strip() for c in r)]
    return [r for r in rows if r[0] != "test_id"]          # drop a header row if present


def count(rt: Path | None = None) -> dict:
    rt = root(rt)
    led = read_ledger(rt)
    rounds = {}
    # Round 1
    r1_cards = _files(rt, "hypotheses/H-*.yaml")
    r1_arch = _files(rt, "hypotheses/archive/H-*.yaml")
    r1_mde = _files(rt, "experiments/*/runs/*/mde.json")
    rounds["1"] = {"cards_written": len(r1_cards), "card_files": r1_cards,
                   "archived_earlier_versions": len(r1_arch),
                   "power_tests": {"power_log_rows": 0, "power_record_files": 0, "experiment_mde_files": len(r1_mde),
                                   "files": r1_mde}}
    for rd, cards_glob in (("2", "round2/cards/*.yaml"), ("3", "round3/cards/*.yaml"), ("4", "round4/cards/*.yaml")):
        cards = _files(rt, cards_glob)
        log = _tsv_rows(rt / f"round{rd}" / "power_log.tsv")
        recs = [f for f in _files(rt, f"round{rd}/power/*/*.json") if not f.endswith("sensitivity.json")]
        sens = [f for f in _files(rt, f"round{rd}/power/*/*.json") if f.endswith("sensitivity.json")]
        rounds[rd] = {"cards_written": len(cards), "card_files": cards,
                      "power_tests": {"power_log_rows": len(log), "power_record_files": len(recs),
                                      "sensitivity_files": len(sens),
                                      "power_record_dirs": len({Path(f).parent.name for f in recs}),
                                      "experiment_mde_files": 0}}
    for rd in rounds:
        rows = [r for r in led if r["round"].strip() == rd]
        rounds[rd]["trials"] = len(rows)
        rounds[rd]["trial_ids"] = [r["run_id"] for r in rows]
    # distinct card tests that reached any power gate
    gated = set()
    for rd in ("2", "3", "4"):
        for r in _tsv_rows(rt / f"round{rd}" / "power_log.tsv"):
            gated.add(r[0] if rd != "2" else r[1])       # round 2 log: card, test_id, ...
    gated |= {Path(f).parts[1] for f in r1_mde}         # Round 1 experiment ids with an MDE computation
    tot_cards = sum(v["cards_written"] for v in rounds.values())
    tot_power = sum(max(v["power_tests"]["power_log_rows"], v["power_tests"]["power_record_files"])
                    + v["power_tests"]["experiment_mde_files"] for v in rounds.values())
    return {"written_utc": utc_now(), "commit": head_sha(rt), "generator": "python -m src.round4.search_count",
            "by_round": rounds,
            "totals": {"cards_written": tot_cards,
                       "cards_written_incl_archived_versions": tot_cards + rounds["1"]["archived_earlier_versions"],
                       "power_tests_run": tot_power, "trials": len(led),
                       "card_tests_reaching_a_power_gate": len(gated),
                       "distinct_cards_or_experiments_reaching_a_power_gate": len({g.split(":")[0] for g in gated})},
            "card_tests_reaching_a_power_gate": sorted(gated),
            "deflated_sharpe_trial_count": max(len(led), len(gated)),
            "notes": ["power_tests_run per round = max(power_log rows, record files) + Round 1 MDE files; "
                      "sensitivity files are not counted as separate power tests",
                      "the card adversary's Round 3 power runs are not logged anywhere (correction C5) and are "
                      "not counted"]}


def main(argv=None) -> int:
    rt = root()
    res = count(rt)
    write_json(rt / "round4" / "facts" / "search_count.json", res)
    print(json.dumps({"by_round": {k: {kk: vv for kk, vv in v.items() if kk not in ("card_files", "trial_ids")}
                                   for k, v in res["by_round"].items()}, "totals": res["totals"],
                      "deflated_sharpe_trial_count": res["deflated_sharpe_trial_count"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
