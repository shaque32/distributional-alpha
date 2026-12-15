"""Code checks that a director-approved gate must pass (governance/approval_mode.yaml).

Each check returns (ok, detail). The conductor re-runs them; the director cannot assert them.
"""
from __future__ import annotations

import csv
import glob
import subprocess
import sys

import yaml

from src.conductor.common import ROOT


def tests_pass(_=None):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no output"])[-1]


def cards_valid(_=None):
    from src.conductor.cli import card_paths, validate_card
    paths = card_paths()
    bad = [p.name for p in paths if validate_card(p)]
    return (bool(paths) and not bad), f"{len(paths)} cards, invalid: {bad}"


def checkpoint_exists(n):
    p = ROOT / f"reports/CHECKPOINT_{n}.md"
    ok = p.exists() and "<!-- conductor:start -->" in p.read_text() and "<!-- director:start -->" in p.read_text()
    return ok, str(p.relative_to(ROOT))


def _exists(pattern, what):
    hits = glob.glob(str(ROOT / pattern))
    return bool(hits), f"{len(hits)} {what}"


def citation_reviews_exist(_=None):
    return _exists("reviews/*.citations.md", "citation reviews")


def citations_verified(_=None):
    from src.conductor.cli import card_paths, validate_card
    bad = [p.name for p in card_paths() if validate_card(p, check_citations=True)]
    return not bad, f"cards failing citation check: {bad}"


def adversary_reviews_exist(_=None):
    f = _exists("reviews/*.review.fable.md", "fable reviews")
    o = _exists("reviews/*.review.opus.md", "opus reviews")
    return f[0] and o[0], f"{f[1]}, {o[1]}"


def _registry_rows():
    with open(ROOT / "hypotheses/registry.csv") as f:
        return list(csv.DictReader(f))


def registry_nonempty(_=None):
    rows = _registry_rows()
    return bool(rows), f"{len(rows)} registry rows"


def registry_max_3_confirmatory(_=None):
    ids = {r["id"] for r in _registry_rows()}
    return len(ids) <= 3, f"{len(ids)} confirmatory hypotheses"


def holdout_lock_exists(_=None):
    p = ROOT / "governance/holdout.lock"
    return p.exists(), str(p.relative_to(ROOT))


def audits_exist(_=None):
    return _exists("audit/*.md", "audits")


def results_reviews_exist(_=None):
    return _exists("reviews/results_*.md", "results reviews")


def risk_memos_exist(_=None):
    return _exists("risk/*.md", "risk memos")


def replication_reports_exist(_=None):
    return _exists("replication/final_*/DELTA.md", "final replication delta reports")


def report_lint_clean(_=None):
    from src.conductor.cli import lint_text
    reports = glob.glob(str(ROOT / "reports/report_*.md"))
    if not reports:
        return False, "no final report"
    bad = {r: len(lint_text(open(r).read())) for r in reports}
    return all(v == 0 for v in bad.values()), str(bad)


def run_check(spec: str):
    name, _, arg = spec.partition(":")
    fn = globals().get(name)
    if fn is None:
        return False, f"unknown check {name}"
    return fn(arg or None)
