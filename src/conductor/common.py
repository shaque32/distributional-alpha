"""Shared helpers for the deterministic conductor. No model calls happen here."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_yaml(rel: str | Path):
    with open(ROOT / rel) as f:
        return yaml.safe_load(f)


def load_state() -> dict:
    return json.loads((ROOT / "governance/state.json").read_text())


def save_state(state: dict) -> None:
    (ROOT / "governance/state.json").write_text(json.dumps(state, indent=2) + "\n")


def git(*args: str, check: bool = True) -> str:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout.strip()


def head_sha() -> str:
    return git("rev-parse", "HEAD")


def tree_is_dirty() -> bool:
    return bool(git("status", "--porcelain"))


def protected_paths() -> list[str]:
    return load_yaml("governance/protected_paths.yaml")["protected"]


def is_protected(path: str | Path) -> bool:
    p = Path(path)
    try:
        rel = p.resolve().relative_to(ROOT) if p.is_absolute() else Path(p)
    except ValueError:
        return False
    s = rel.as_posix()
    for prot in protected_paths():
        if prot.endswith("/"):
            if s == prot.rstrip("/") or s.startswith(prot):
                return True
        elif s == prot:
            return True
    return False
