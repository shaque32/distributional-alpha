"""Gate checks. A gate passes only on a user-authored commit to approvals/.

Two checks:
- remote (strong): the GitHub API says the latest commit touching the approval file was authored by an
  approver's GitHub login and carries a verified signature (commits made in GitHub's web UI are signed by GitHub).
- local (weak): the git author email is an approver email. Git author fields can be set by anyone with a shell,
  so a local-only pass is reported as WEAK and `lab wave start` requires the remote check unless the user
  passes --allow-local-approval themselves.
"""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field

import yaml

from src.conductor.common import ROOT, git, load_yaml


@dataclass
class GateResult:
    approval_file: str
    passed: bool
    strength: str = "none"  # none | weak-local | strong-remote
    reasons: list[str] = field(default_factory=list)
    commit: str | None = None


def _approvers():
    return load_yaml("governance/approvers.yaml")["approvers"]


def _remote_commit(sha: str) -> dict | None:
    try:
        url = git("remote", "get-url", "origin")
    except RuntimeError:
        return None
    slug = url.rstrip("/").removesuffix(".git").split("github.com")[-1].lstrip(":/")
    slug = "/".join(slug.split("/")[-2:])
    out = subprocess.run(["gh", "api", f"repos/{slug}/commits/{sha}"], capture_output=True, text=True)
    if out.returncode != 0:
        return None
    return json.loads(out.stdout)


def check_approval(approval_file: str, remote: bool = True) -> GateResult:
    res = GateResult(approval_file=approval_file, passed=False)
    path = ROOT / approval_file
    if not path.exists():
        res.reasons.append(f"{approval_file} does not exist")
        return res
    try:
        doc = yaml.safe_load(path.read_text()) or {}
    except yaml.YAMLError as e:
        res.reasons.append(f"YAML parse error: {e}")
        return res
    if str(doc.get("decision", "")).strip().lower() != "approved":
        res.reasons.append(f"decision is {doc.get('decision')!r}, not 'approved'")
        return res
    approved_sha = str(doc.get("approved_sha", "")).strip()
    if not approved_sha:
        res.reasons.append("approved_sha is empty")
        return res
    anc = subprocess.run(["git", "merge-base", "--is-ancestor", approved_sha, "HEAD"], cwd=ROOT)
    if anc.returncode != 0:
        res.reasons.append(f"approved_sha {approved_sha} is not an ancestor of HEAD (or unknown)")
        return res
    # Protected paths must not change after the approved commit, except the approvals themselves.
    changed = git("diff", "--name-only", approved_sha, "HEAD").splitlines()
    from src.conductor.common import is_protected
    mutable = set(load_yaml("governance/protected_paths.yaml").get("conductor_mutable", []))
    drift = [c for c in changed if is_protected(c) and not c.startswith("approvals/") and c not in mutable]
    if drift:
        res.reasons.append("protected paths changed after approved_sha: " + ", ".join(drift))
        return res
    last = git("log", "-1", "--format=%H%x09%ae%x09%an", "--", approval_file)
    if not last:
        res.reasons.append("approval file is not committed")
        return res
    sha, email, _name = last.split("\t")
    res.commit = sha
    mode = (load_yaml("governance/approval_mode.yaml") or {}).get("mode", "human")
    if mode == "director_auto":
        return _check_director_auto(res, doc, approval_file)
    approvers = _approvers()
    if remote:
        info = _remote_commit(sha)
        if info is not None:
            login = (info.get("author") or {}).get("login")
            verified = ((info.get("commit") or {}).get("verification") or {}).get("verified", False)
            if login in {a["github_login"] for a in approvers} and verified:
                res.passed, res.strength = True, "strong-remote"
                return res
            res.reasons.append(f"remote check failed: author login={login!r}, signature verified={verified}")
        else:
            res.reasons.append("remote check unavailable (commit not on GitHub yet, or gh not authenticated)")
    emails = {e.lower() for a in approvers for e in a.get("emails", [])}
    if email.lower() in emails:
        res.passed, res.strength = True, "weak-local"
        return res
    res.reasons.append(f"local check failed: author email {email!r} is not an approver email")
    return res


def _check_director_auto(res: GateResult, doc: dict, approval_file: str) -> GateResult:
    """Director-approved gate (governance/approval_mode.yaml): evidence cited and code checks re-run."""
    from src.gates.checks import run_check
    if str(doc.get("approver", "")).strip() != "director":
        res.reasons.append("director_auto mode: approver must be 'director'")
        return res
    if not doc.get("evidence"):
        res.reasons.append("director_auto mode: evidence list is empty")
        return res
    waves = load_yaml("governance/waves.yaml")["waves"]
    checks = next((w.get("checks", []) for w in waves.values() if w["requires"] == approval_file), [])
    failed = []
    for c in checks:
        ok, detail = run_check(c)
        if not ok:
            failed.append(f"{c} ({detail})")
    if failed:
        res.reasons.append("code checks failed: " + "; ".join(failed))
        return res
    res.passed, res.strength = True, "director-auto"
    return res
