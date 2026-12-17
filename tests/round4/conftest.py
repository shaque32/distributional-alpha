import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def _git(rt, *a):
    subprocess.run(["git", *a], cwd=rt, check=True, capture_output=True)


@pytest.fixture
def tmp_repo(tmp_path):
    """A throwaway git repository with round4/rules.yaml, uv.lock and an initial commit."""
    rt = tmp_path / "repo"
    (rt / "round4").mkdir(parents=True)
    shutil.copy(REPO / "round4" / "rules.yaml", rt / "round4" / "rules.yaml")
    (rt / "uv.lock").write_text("lock\n")
    (rt / ".gitignore").write_text("data/cache/\n__pycache__/\n.pytest_cache/\n")
    _git(rt, "init", "-q", "-b", "main")
    _git(rt, "config", "user.email", "test@example.invalid")
    _git(rt, "config", "user.name", "test")
    _git(rt, "config", "commit.gpgsign", "false")
    _git(rt, "add", "-A")
    _git(rt, "commit", "-q", "-m", "init")
    return rt
