"""Contact scan (spec s4 item 8): counts only. Matched strings are never written, printed or returned.

    python -m src.closeout.contact_scan      # writes closeout/facts/contact_scan.json

Scans every tracked file (git ls-files), the working-tree logs/ directory, and all commit messages and
author/committer identities in history for e-mail-address patterns. noreply@anthropic.com and GitHub noreply
addresses are allowed bot identities and are counted separately.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from src.round4.common import head_sha, root, utc_now, write_json

EMAIL = re.compile(r"(?<![A-Za-z0-9._%+\-])[A-Za-z0-9][A-Za-z0-9._%+\-]*@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}\b")
PROTECTED = ("approvals/", "governance/", "templates/", "src/conductor/", "src/gates/", ".claude/", ".github/",
             "tests/test_known_answer.py", "tests/test_leakage.py")


def is_allowed(addr: str) -> bool:
    a = addr.lower()
    return a == "noreply@anthropic.com" or a.endswith("@users.noreply.github.com") or a == "noreply@github.com"


def is_protected(path: str) -> bool:
    return any(path == p or path.startswith(p) for p in PROTECTED)


def scan_text(text: str) -> tuple[int, list[int]]:
    """(count of non-allowed addresses, 1-based line numbers of lines with one) and the allowed count via scan_split."""
    bad_lines = []
    n = 0
    for i, ln in enumerate(text.splitlines(), 1):
        k = sum(1 for m in EMAIL.findall(ln) if not is_allowed(m))
        if k:
            n += k
            bad_lines.append(i)
    return n, bad_lines


def _allowed_count(text: str) -> int:
    return sum(1 for m in EMAIL.findall(text) if is_allowed(m))


def _git(rt: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=rt, capture_output=True, text=True, errors="replace").stdout


def scan(rt: Path | None = None) -> dict:
    rt = root(rt)
    files = [f for f in _git(rt, "ls-files").splitlines() if f]
    hits_unprot, hits_prot, allowed_files = [], [], 0
    seen = set()
    binary_skipped: list[str] = []

    def scan_file(rel: str, tracked: bool):
        nonlocal allowed_files
        p = rt / rel
        if not p.is_file() or rel in seen:
            return
        seen.add(rel)
        try:
            raw = p.read_bytes()
        except OSError:
            return
        if b"\0" in raw[:8192]:          # binary file: not text, not scanned
            binary_skipped.append(rel)
            return
        text = raw.decode("utf-8", errors="ignore")
        n, lines = scan_text(text)
        allowed_files += _allowed_count(text)
        if n:
            ent = {"path": rel, "tracked": tracked, "non_allowed_matches": n, "line_numbers": lines}
            (hits_prot if is_protected(rel) else hits_unprot).append(ent)

    for f in files:
        scan_file(f, True)
    logs = rt / "logs"
    if logs.is_dir():
        for p in sorted(logs.rglob("*")):
            if p.is_file():
                scan_file(str(p.relative_to(rt)), str(p.relative_to(rt)) in set(files))
    # history: identities and messages
    SEP = "\x1e"
    meta = _git(rt, "log", "--all", f"--format=%H{SEP}%an{SEP}%ae{SEP}%cn{SEP}%ce{SEP}%B{SEP}END_OF_COMMIT")
    commits = [c for c in meta.split(f"{SEP}END_OF_COMMIT") if c.strip()]
    meta_bad = meta_allowed = msg_bad = msg_allowed = 0
    commits_meta, commits_msg = set(), set()
    for c in commits:
        parts = c.strip("\n").split(SEP)
        if len(parts) < 6:
            continue
        h, an, ae, cn, ce, body = parts[0], parts[1], parts[2], parts[3], parts[4], SEP.join(parts[5:])
        for field in (an, ae, cn, ce):
            for m in EMAIL.findall(field):
                if is_allowed(m):
                    meta_allowed += 1
                else:
                    meta_bad += 1
                    commits_meta.add(h)
        # address-like identity fields (the email field itself is an address even if the regex missed it)
        for em in (ae, ce):
            if em and not EMAIL.search(em) and "@" in em:
                meta_bad += 1
                commits_meta.add(h)
        for m in EMAIL.findall(body):
            if is_allowed(m):
                msg_allowed += 1
            else:
                msg_bad += 1
                commits_msg.add(h)
    return {
        "written_utc": utc_now(), "commit": head_sha(rt), "generator": "python -m src.closeout.contact_scan",
        "policy": "counts and file paths only; matched strings are never recorded",
        "allowed_identities": ["noreply@anthropic.com", "GitHub noreply addresses"],
        "files_scanned": len(seen), "binary_files_skipped": len(binary_skipped), "tracked_files": len(files), "commits_scanned": len(commits),
        "categories": {
            "tracked_file_in_unprotected_path": {"files": len(hits_unprot),
                                                 "matches": sum(h["non_allowed_matches"] for h in hits_unprot),
                                                 "paths": [h["path"] for h in hits_unprot]},
            "tracked_file_in_protected_path": {"files": len(hits_prot),
                                               "matches": sum(h["non_allowed_matches"] for h in hits_prot),
                                               "paths": [h["path"] for h in hits_prot]},
            "commit_metadata": {"commits": len(commits_meta), "matches": meta_bad},
            "commit_message": {"commits": len(commits_msg), "matches": msg_bad},
        },
        "allowed_bot_identity_counts": {"in_files": allowed_files, "in_commit_metadata": meta_allowed,
                                        "in_commit_messages": msg_allowed},
        "_line_numbers_for_director": {h["path"]: h["line_numbers"] for h in hits_unprot + hits_prot},
    }


def main(argv=None) -> int:
    rt = root()
    res = scan(rt)
    write_json(rt / "closeout" / "facts" / "contact_scan.json", res)
    print(json.dumps({"categories": res["categories"], "allowed": res["allowed_bot_identity_counts"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
