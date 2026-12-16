"""Resolve report placeholders into numbers (spec section 10: prose never carries a number typed by a model).

Placeholders: {{run:<path to a JSON file under the repo>#<dotted.key>}} and {{lab:<key>}}, where lab keys are read
from governance/state.json (trial_count, holdout.ingested, ...). Every placeholder must resolve, or rendering fails.
Floats are shown to 3 significant decimals unless the key ends in a count. Writes reports/rendered/<name>
and prints the path; the source file stays the version of record.

Usage: python -m src.evaluation.render_report reports/report_1.md
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAT = re.compile(r"\{\{(run|lab):([^}#]+)(?:#([^}]+))?\}\}")


class RenderError(ValueError):
    pass


def _dig(d, key: str):
    for k in key.split("."):
        if isinstance(d, dict) and k in d:
            d = d[k]
        elif isinstance(d, list) and k.isdigit() and int(k) < len(d):
            d = d[int(k)]
        else:
            raise RenderError(f"key {key!r} not found")
    return d


def fmt(v) -> str:
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return f"{v:,}"
    if isinstance(v, float):
        if v != v:
            return "not available"
        a = abs(v)
        return f"{v:.3f}" if a >= 0.001 or v == 0 else f"{v:.2e}"
    if isinstance(v, str):
        return v[:10] if re.match(r"^\d{4}-\d\d-\d\dT00:00:00", v) else v
    raise RenderError(f"value of type {type(v).__name__} cannot be shown in prose")


def resolve(kind: str, path: str, key: str | None, root: Path = ROOT):
    if kind == "lab":
        state = json.loads((root / "governance" / "state.json").read_text())
        return _dig(state, path.strip())
    p = (root / path.strip()).resolve()
    if root.resolve() not in p.parents or not p.is_file():
        raise RenderError(f"{path}: not a file in the repository")
    if not key:
        raise RenderError(f"{path}: placeholder without #key")
    return _dig(json.loads(p.read_text()), key.strip())


def render(text: str, root: Path = ROOT) -> str:
    def sub(m):
        return fmt(resolve(m.group(1), m.group(2), m.group(3), root))
    return PAT.sub(sub, text)


def main(argv: list[str]) -> int:
    src = Path(argv[0])
    out = ROOT / "reports" / "rendered" / src.name      # outside the reports/report_*.md lint glob
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(src.read_text()))
    print(out.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
