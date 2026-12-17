"""Round 4 run contract (SPEC_R4 s5.9) for every counted run and every scoring run.

    python -m src.round4.contract record-tests      # run known-answer + leakage tests on a clean tree at HEAD
    python -m src.round4.contract check             # clean tree and a passing test record for HEAD
    python -m src.round4.contract manifest --seed N --input PATH ... [--output out.json]

The test record is keyed by the commit SHA and kept in data/cache/round4_tests/<sha>.json (gitignored), so writing
it does not dirty the tree; the run manifest copies the record (with the junit sha256) into the committed run output.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from src.round4.common import dirty_paths, head_sha, root, sha256_file, utc_now, write_json

CONTRACT_TESTS = ("tests/test_known_answer.py", "tests/test_leakage.py")


class ContractError(Exception):
    pass


def results_dir(rt: Path) -> Path:
    return rt / "data" / "cache" / "round4_tests"


def require_clean(rt: Path | None = None) -> None:
    rt = root(rt)
    d = dirty_paths(rt)
    if d:
        raise ContractError(f"refused: working tree is dirty ({len(d)} paths, e.g. {d[:5]})")


def contract_status(rt: Path | None = None) -> dict:
    """The real result of the clean-tree check, for storage in a run or gate record (replaces static warning text)."""
    rt = root(rt)
    d = dirty_paths(rt)
    return {"check": "src.round4.contract.require_clean", "clean": not d, "dirty_path_count": len(d),
            "commit": head_sha(rt), "utc": utc_now()}


def refuse_unless_clean(rt: Path | None = None) -> dict:
    """Call before any computation that writes a gate input or gate record. Raises ContractError on a dirty tree;
    otherwise returns the real check result (clean true, commit, utc) to store in the record."""
    rt = root(rt)
    require_clean(rt)
    return contract_status(rt)


def record_tests(rt: Path | None = None, python: str = sys.executable) -> dict:
    """Run the known-answer and leakage tests on a clean tree and store a result keyed by HEAD."""
    rt = root(rt)
    require_clean(rt)
    sha = head_sha(rt)
    out = results_dir(rt)
    out.mkdir(parents=True, exist_ok=True)
    junit = out / f"{sha}.junit.xml"
    r = subprocess.run([python, "-m", "pytest", "-q", "-p", "no:cacheprovider", *CONTRACT_TESTS,
                        f"--junitxml={junit}"], cwd=rt, capture_output=True, text=True)
    counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    if junit.exists():
        for ts in ET.parse(junit).getroot().iter("testsuite"):
            for k in counts:
                counts[k] += int(ts.get(k, 0))
    if head_sha(rt) != sha:
        raise ContractError("HEAD moved while the tests ran")
    passed = r.returncode == 0 and counts["tests"] > 0 and counts["failures"] == 0 and counts["errors"] == 0
    res = {"commit": sha, "utc": utc_now(), "tests": list(CONTRACT_TESTS), "returncode": r.returncode,
           **counts, "passed": passed, "clean_tree": not dirty_paths(rt),
           "junit": str(junit.relative_to(rt)), "junit_sha256": sha256_file(junit) if junit.exists() else None}
    write_json(out / f"{sha}.json", res)
    return res


def require_tests_passed(rt: Path | None = None) -> dict:
    rt = root(rt)
    sha = head_sha(rt)
    p = results_dir(rt) / f"{sha}.json"
    if not p.exists():
        raise ContractError(f"refused: no known-answer/leakage test record for commit {sha}; run record-tests")
    res = json.loads(p.read_text())
    if res.get("commit") != sha or not res.get("passed") or not res.get("clean_tree"):
        raise ContractError(f"refused: test record for {sha} is not a clean pass")
    j = rt / res["junit"]
    if not j.exists() or sha256_file(j) != res["junit_sha256"]:
        raise ContractError("refused: junit file missing or altered")
    return res


def check(rt: Path | None = None) -> dict:
    rt = root(rt)
    require_clean(rt)
    return require_tests_passed(rt)


def manifest(seed: int, inputs: list[str | Path], rt: Path | None = None, outputs: list[str] | None = None,
             extra: dict | None = None) -> dict:
    """Run manifest. Refuses on a dirty tree or without a passing test record for HEAD."""
    rt = root(rt)
    tests = check(rt)
    if not isinstance(seed, int):
        raise ContractError("seed must be an integer")
    ins = {}
    for p in inputs:
        pp = Path(p)
        full = pp if pp.is_absolute() else rt / pp
        if not full.exists():
            raise ContractError(f"refused: input {p} does not exist")
        ins[str(p)] = sha256_file(full)
    lock = rt / "uv.lock"
    if not lock.exists():
        raise ContractError("refused: uv.lock missing")
    return {"commit": head_sha(rt), "utc": utc_now(), "seed": seed, "lockfile": "uv.lock",
            "lockfile_sha256": sha256_file(lock), "inputs_sha256": ins, "outputs": list(outputs or []),
            "contract_tests": tests, **(extra or {})}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.round4.contract")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("record-tests")
    sub.add_parser("check")
    m = sub.add_parser("manifest")
    m.add_argument("--seed", type=int, required=True)
    m.add_argument("--input", action="append", default=[])
    m.add_argument("--output")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "record-tests":
            res = record_tests()
            print(json.dumps(res, indent=1))
            return 0 if res["passed"] else 1
        if a.cmd == "check":
            print(json.dumps(check(), indent=1))
            return 0
        man = manifest(a.seed, a.input)
        if a.output:
            write_json(Path(a.output), man)
        print(json.dumps(man, indent=1))
        return 0
    except ContractError as e:
        print(str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
