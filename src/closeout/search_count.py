"""Single search-count generator (close-out E4).

    python -m src.closeout.search_count      # writes closeout/facts/search_count.json

Rules: header rows are not tests; repeated runs of one (card, design_version) count once; stub or "not built" cards
are listed but not counted as written. This is the only code path that writes a search count.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import yaml

from src.round4.common import head_sha, root, utc_now, write_json
from src.round4.state import read_ledger

HEADER_CELLS = {"utc", "test_id", "card"}


def _files(rt: Path, pattern: str) -> list[str]:
    return sorted(str(p.relative_to(rt)) for p in rt.glob(pattern) if p.is_file())


def _tsv(p: Path) -> list[list[str]]:
    if not p.exists():
        return []
    rows = [r for r in csv.reader(open(p), delimiter="\t") if r and any(c.strip() for c in r)]
    return [r for r in rows if r[0].strip() not in HEADER_CELLS]


def _is_stub(p: Path) -> bool:
    try:
        d = yaml.safe_load(p.read_text()) or {}
    except Exception:
        return False
    return "not built" in str(d.get("status", "")).lower() if isinstance(d, dict) else False


def _split_cards(rt: Path, files: list[str]) -> tuple[list[str], list[str]]:
    written, stubs = [], []
    for f in files:
        (stubs if _is_stub(rt / f) else written).append(f)
    return written, stubs


def _read_jsonl_count(p: Path) -> int:
    return sum(1 for ln in p.read_text().splitlines() if ln.strip()) if p.exists() else 0


def count(rt: Path | None = None) -> dict:
    rt = root(rt)
    led = read_ledger(rt)
    by_round: dict[str, dict] = {}
    tests: dict[str, set] = {"1": set(), "2": set(), "3": set(), "4": set()}

    # Round 1: experiment ids with an MDE computation
    r1_mde = _files(rt, "experiments/*/runs/*/mde.json")
    tests["1"] = {Path(f).parts[1] for f in r1_mde}
    cards = {"1": _files(rt, "hypotheses/H-*.yaml"), "2": _files(rt, "round2/cards/*.yaml"),
             "3": _files(rt, "round3/cards/*.yaml"), "4": _files(rt, "round4/cards/*.yaml")}
    # Round 2 log: card, test_id, version, ...; Round 3 log: test_id, version, ...
    for r in _tsv(rt / "round2" / "power_log.tsv"):
        tests["2"].add(r[1])
    for r in _tsv(rt / "round3" / "power_log.tsv"):
        tests["3"].add(r[0])
    r4_rows = list(csv.DictReader(open(rt / "round4" / "power_log.tsv"), delimiter="\t")) \
        if (rt / "round4" / "power_log.tsv").exists() else []
    r4_keys = {(x["card"], x["design_version"]) for x in r4_rows if x.get("card") not in (None, "", "card")}
    tests["4"] = {f"{c}:v{v}" for c, v in r4_keys}

    for rd in ("1", "2", "3", "4"):
        written, stubs = _split_cards(rt, cards[rd])
        rows = [r for r in led if r["round"].strip() == rd]
        by_round[rd] = {"cards_written": len(written), "card_files_written": written,
                        "stub_cards_not_counted": stubs,
                        "card_tests_reaching_a_power_gate": len(tests[rd]),
                        "card_tests": sorted(tests[rd]),
                        "trials": len(rows), "trial_ids": [r["run_id"] for r in rows]}
    cards_total = sum(v["cards_written"] for v in by_round.values())
    tests_total = sum(v["card_tests_reaching_a_power_gate"] for v in by_round.values())
    trials = len(led)
    dp = rt / "closeout" / "desk_rejected.yaml"
    desk = None
    if dp.exists():
        d = yaml.safe_load(dp.read_text())
        items = d.get("themes", d) if isinstance(d, dict) else d
        desk = len(items) if items is not None else 0
    return {"written_utc": utc_now(), "commit": head_sha(rt), "generator": "python -m src.closeout.search_count",
            "rules": ["header rows are not tests",
                      "repeated runs of one (card, design_version) count once",
                      "stub or 'not built' cards are listed but not counted as written"],
            "by_round": by_round,
            "totals": {"cards_written": cards_total, "card_tests_reaching_a_power_gate": tests_total,
                       "trials": trials},
            "deflated_sharpe_trial_count": max(trials, tests_total),
            "pre_screens": _read_jsonl_count(rt / "closeout" / "facts" / "prescreens.jsonl"),
            "desk_rejected_themes": desk}


def main(argv=None) -> int:
    rt = root()
    res = count(rt)
    write_json(rt / "closeout" / "facts" / "search_count.json", res)
    print(json.dumps({"totals": res["totals"], "deflated_sharpe_trial_count": res["deflated_sharpe_trial_count"],
                      "pre_screens": res["pre_screens"], "desk_rejected_themes": res["desk_rejected_themes"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
