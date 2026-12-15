"""Entry point for every recorded result: python -m src.run experiments/<id>/config.yaml (spec section 10).

Wave 0 skeleton: enforces the run contract (clean tree, leakage and known-answer tests pass, run directory with
provenance, trial counter increment). The experiment body is implemented by the builder in Wave 4.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m src.run experiments/<id>/config.yaml", file=sys.stderr)
        return 2
    from src.conductor.common import head_sha, load_state, save_state, tree_is_dirty
    if tree_is_dirty():
        print("refusing to run on a dirty git tree", file=sys.stderr)
        return 1
    cfg_path = ROOT / argv[0]
    cfg = yaml.safe_load(cfg_path.read_text())
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_leakage.py", "tests/test_known_answer.py"], cwd=ROOT)
    if tests.returncode != 0:
        print("leakage or known-answer tests failed; run not recorded", file=sys.stderr)
        return 1
    run_dir = cfg_path.parent / "runs" / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    run_dir.mkdir(parents=True)
    state = load_state()
    state["trial_count"] = int(state.get("trial_count", 0)) + 1
    save_state(state)
    inputs = {p: _sha_file(ROOT / p) for p in cfg.get("inputs", [])}
    lock = ROOT / "uv.lock"
    meta = {"config": cfg, "git_sha": head_sha(), "lockfile_sha256": _sha_file(lock) if lock.exists() else None,
            "seed": cfg.get("seed"), "inputs_sha256": inputs, "trial_number": state["trial_count"]}
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=2))
    raise NotImplementedError("experiment body is implemented in Wave 4 for approved hypotheses only")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
