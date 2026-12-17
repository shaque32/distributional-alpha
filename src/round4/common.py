"""Shared helpers for Round 4 code: repository root, rules.yaml, hashing, git and UTC time."""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
ZERO64 = "0" * 64


def root(path: str | Path | None = None) -> Path:
    """Repository root: explicit argument, else $R4_ROOT (tests), else this checkout."""
    if path is not None:
        return Path(path).resolve()
    env = os.environ.get("R4_ROOT")
    return Path(env).resolve() if env else ROOT


def rules(rt: Path | None = None) -> dict:
    return yaml.safe_load((root(rt) / "round4" / "rules.yaml").read_text())


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: str | Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(rt: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", *args], cwd=rt, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def git_ok(rt: Path, *args: str) -> bool:
    return subprocess.run(["git", *args], cwd=rt, capture_output=True, text=True).returncode == 0


def head_sha(rt: Path) -> str:
    return git(rt, "rev-parse", "HEAD")


def dirty_paths(rt: Path) -> list[str]:
    """Tracked modifications and untracked, non-ignored files."""
    out = git(rt, "status", "--porcelain", "--untracked-files=all")
    return [ln[3:] for ln in out.splitlines() if ln.strip()]


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=_jsonable)


def _jsonable(o):
    try:
        import numpy as np
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.bool_):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
    except ImportError:  # pragma: no cover
        pass
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))


def write_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, default=_jsonable) + "\n")
