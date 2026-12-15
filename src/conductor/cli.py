"""`lab`: the deterministic conductor CLI (spec section 4.1). Run `lab status` before any action.

The conductor owns state, budgets, schema validation, the index, the registry, trial counts and the ledger.
It does not call models itself inside Claude Code: it prints the exact brief, model and effort for each
launch, and the director passes them verbatim to the subagent tool (see reports/platform_verification.yaml).
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

from src.conductor.common import ROOT, git, head_sha, is_protected, load_state, load_yaml, save_state, tree_is_dirty


# ---------- cards ----------
def _schema():
    return load_yaml("hypotheses/SCHEMA.yaml")


def card_paths() -> list[Path]:
    return sorted((ROOT / "hypotheses").glob("H-*.yaml"))  # archive/ is not globbed


def validate_card(path: Path, check_citations: bool = False) -> list[str]:
    import jsonschema
    errs: list[str] = []
    try:
        card = yaml.safe_load(path.read_text())
    except yaml.YAMLError as e:
        return [f"YAML parse error: {e}"]
    v = jsonschema.Draft202012Validator(_schema())
    errs += [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in v.iter_errors(card)]
    if isinstance(card, dict):
        if path.stem != card.get("id"):
            errs.append(f"file name {path.stem} does not match id {card.get('id')}")
        if str(card.get("id", "")).startswith("H-rates") and card.get("transmission_channel") == "not_applicable":
            errs.append("rates cards must name a transmission channel")
        verified = _verified_urls() if check_citations else None
        for i, ev in enumerate(card.get("evidence") or [] if check_citations else []):
            if isinstance(ev, dict) and ev.get("type") == "observed" and ev.get("citation_url") not in verified:
                errs.append(f"evidence/{i}: citation_url not in data/verified_sources.csv")
    return errs


def _verified_urls() -> set[str]:
    p = ROOT / "data/verified_sources.csv"
    with open(p) as f:
        return {r["url"] for r in csv.DictReader(f)}


def cmd_validate(args) -> int:
    paths = [Path(p) for p in args.paths] or card_paths()
    bad = 0
    for p in paths:
        errs = validate_card(p, check_citations=args.citations)
        print(f"{'OK  ' if not errs else 'FAIL'} {p}")
        for e in errs:
            print(f"     - {e}")
        bad += bool(errs)
    print(f"{len(paths)} card(s), {bad} invalid")
    return 1 if bad else 0


def cmd_index(args) -> int:
    rows = []
    for p in card_paths():
        c = yaml.safe_load(p.read_text()) or {}
        rows.append({"id": c.get("id"), "version": c.get("version"),
                     "domain": "_".join(str(c.get("id", "")).split("-")[1:-1]),
                     "author_agent": c.get("author_agent"), "status": c.get("status"),
                     "claim_level": c.get("claim_level"), "transmission_channel": c.get("transmission_channel"),
                     "target": c.get("target"), "horizon_months": c.get("horizon_months"),
                     "schema_valid": not validate_card(p), "citations_verified": "pending",
                     "path": p.relative_to(ROOT).as_posix()})
    with open(ROOT / "hypotheses/INDEX.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "version", "domain", "author_agent", "status", "claim_level",
                                          "transmission_channel", "target", "horizon_months", "schema_valid",
                                          "citations_verified", "path"])
        w.writeheader()
        w.writerows(rows)
    print(f"INDEX.csv rebuilt: {len(rows)} card(s)")
    return 0


# ---------- gates and waves ----------
def cmd_gate(args) -> int:
    from src.gates.gates import check_approval
    f = args.target if args.target.endswith(".yaml") else f"approvals/gate_{args.target}.yaml"
    r = check_approval(f, remote=not args.local_only)
    print(f"{f}: {'PASSED (' + r.strength + ')' if r.passed else 'NOT PASSED'}")
    for reason in r.reasons:
        print(f"  - {reason}")
    return 0 if r.passed else 1


def cmd_wave_start(args) -> int:
    from src.gates.gates import check_approval
    waves = load_yaml("governance/waves.yaml")["waves"]
    w = str(args.wave)
    if w not in waves:
        print(f"unknown wave {w}")
        return 2
    state = load_state()
    running = [k for k, v in state.get("wave_status", {}).items() if v == "running"]
    if running:
        print(f"refusing: wave(s) {running} still running; checkpoint them first")
        return 1
    r = check_approval(waves[w]["requires"], remote=True)
    if not r.passed or (r.strength == "weak-local" and not args.allow_local_approval):
        print(f"refusing to start wave {w}: {waves[w]['requires']} not passed with a remote-verified user commit")
        for reason in r.reasons:
            print(f"  - {reason}")
        return 1
    state["current_wave"] = w
    state.setdefault("wave_status", {})[w] = "running"
    state.setdefault("approvals", {})[waves[w]["requires"]] = {"commit": r.commit, "strength": r.strength}
    save_state(state)
    print(f"wave {w} started; agents: {', '.join(waves[w]['agents'])}")
    return 0


def cmd_wave_done(args) -> int:
    state = load_state()
    w = str(args.wave)
    if state.get("wave_status", {}).get(w) != "running":
        print(f"wave {w} is not running")
        return 1
    if not (ROOT / f"reports/CHECKPOINT_{w}.md").exists():
        print(f"refusing: reports/CHECKPOINT_{w}.md does not exist")
        return 1
    state["wave_status"][w] = "done"
    save_state(state)
    print(f"wave {w} marked done")
    return 0


def cmd_archive(args) -> int:
    """Archive the current version of a domain's cards before an amendment pass."""
    import shutil
    arch = ROOT / "hypotheses/archive"
    arch.mkdir(exist_ok=True)
    n = 0
    for p in card_paths():
        if args.domain and not p.stem.startswith(f"H-{args.domain}-"):
            continue
        c = yaml.safe_load(p.read_text())
        dest = arch / f"{p.stem}.v{c['version']}.yaml"
        if not dest.exists():
            shutil.copy2(p, dest)
            n += 1
    print(f"archived {n} card version(s)")
    return 0


def cmd_rank(args) -> int:
    """Rank cards by mean priority score (code, not the scorer); cards whose citation review is not 'pass' rank last."""
    rows = list(csv.DictReader(open(ROOT / "hypotheses/scores.csv")))
    out = []
    for r in rows:
        vals = [int(r[k]) for k in ("plausibility", "novelty", "data_access", "feasibility")]
        rev = ROOT / f"reviews/{r['card_id']}.citations.md"
        verdict = "missing"
        if rev.exists():
            m = re.search(r"citations:\s*(pass|weak|fail)", rev.read_text())
            verdict = m.group(1) if m else "unparsed"
        out.append((verdict == "pass", sum(vals) / 4, vals[3], r["card_id"], verdict))
    out.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    with open(ROOT / "hypotheses/ranking.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "card_id", "mean_score", "feasibility", "citations", "selected_for_adversaries"])
        for i, (ok, mean, feas, cid, v) in enumerate(out, 1):
            w.writerow([i, cid, f"{mean:.2f}", feas, v, i <= args.top])
    for i, (ok, mean, feas, cid, v) in enumerate(out, 1):
        print(f"{i:>2} {cid:<26} mean={mean:.2f} feas={feas} citations={v}{'  <- top' if i <= args.top else ''}")
    return 0


# ---------- launch briefs ----------
def _agent_def(role: str) -> tuple[dict, str]:
    text = (ROOT / f".claude/agents/{role}.md").read_text()
    _, fm, body = text.split("---", 2)
    return yaml.safe_load(fm), body.strip()


def cmd_brief(args) -> int:
    fm, body = _agent_def(args.role)
    budgets = load_yaml("governance/budgets.yaml")
    out = {"subagent_type": fm["name"], "model": fm["model"], "effort": fm["effort"], "tools": fm["tools"],
           "fallback_if_custom_agent_unavailable": {"subagent_type": "general-purpose",
                                                    "model": fm["model"].split("-")[1], "effort": fm["effort"],
                                                    "prepend_definition_body": True},
           "max_web_fetches": budgets["max_web_fetches_per_agent"]}
    print(json.dumps(out, indent=2))
    if args.template:
        print("\n--- brief ---\n" + (ROOT / "templates" / args.template).read_text())
    return 0


# ---------- path checks ----------
def cmd_check_paths(args) -> int:
    changed = git("diff", "--name-only", f"{args.base}...HEAD").splitlines()
    roles = load_yaml("governance/roles.yaml")
    mutable = set(load_yaml("governance/protected_paths.yaml").get("conductor_mutable", []))
    bad = []
    for c in changed:
        if args.role:
            globs = roles[args.role]["writes"]
            if not any(fnmatch.fnmatch(c, g) for g in globs):
                bad.append(f"{c}: outside {args.role} write allowlist")
        elif is_protected(c) and not c.startswith("approvals/") and c not in mutable:
            bad.append(f"{c}: protected path")
    for b in bad:
        print(f"VIOLATION {b}")
    print(f"{len(changed)} changed file(s), {len(bad)} violation(s)")
    return 1 if bad else 0


# ---------- catalog, citations, reports ----------
def cmd_catalog(args) -> int:
    from src.ingestion.guard import check_catalog
    res = check_catalog()
    ok = sum(v == "ok" for v in res.values())
    for k, v in res.items():
        print(f"{'INGESTIBLE' if v == 'ok' else 'REFUSED   '} {k}: {v}")
    print(f"{ok} of {len(res)} catalog entries ingestible")
    return 0


NUM = re.compile(r"(?<![\w{§.])[-+]?\d+(?:,\d{3})*(?:\.\d+)?%?(?![\w}])")
ALLOWED = re.compile(r"^(?:\d{4}-\d{2}-\d{2}|[0-9])$")


def lint_text(text: str) -> list[str]:
    """Flag numbers in prose that are not run/lab placeholders. Single digits, ISO dates, section refs
    (§4.7), hypothesis ids (H1) and gate/wave names are allowed."""
    stripped = re.sub(r"\{\{[^}]+\}\}", "", text)
    stripped = re.sub(r"`[^`]*`", "", stripped)
    stripped = re.sub(r"\[[^\]]*\]\([^)]*\)", "", stripped)
    out = []
    for i, line in enumerate(stripped.splitlines(), 1):
        for m in NUM.finditer(line):
            tok = m.group(0)
            if ALLOWED.match(tok) or re.match(r"^\d{4}$", tok):
                continue
            out.append(f"line {i}: number {tok!r} is not a placeholder")
    return out


def cmd_lint(args) -> int:
    text = Path(args.path).read_text()
    if args.section:
        m = re.search(rf"<!-- {args.section}:start -->(.*?)<!-- {args.section}:end -->", text, re.S)
        text = m.group(1) if m else ""
    errs = lint_text(text)
    for e in errs:
        print(e)
    print(f"{len(errs)} lint finding(s)")
    return 1 if errs else 0


# ---------- status and checkpoint ----------
def _pytest_summary() -> str:
    r = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider"], cwd=ROOT,
                       capture_output=True, text=True)
    lines = [l.strip("= ") for l in r.stdout.splitlines() if re.search(r"\d+ (passed|failed|error)", l)]
    return lines[-1] if lines else "no summary (exit code %d)" % r.returncode


def _dirty(ignore: str | None = None) -> bool:
    lines = [l for l in git("status", "--porcelain").splitlines() if l.strip()]
    if ignore:
        lines = [l for l in lines if not l.endswith(ignore)]
    return bool(lines)


def status_dict(run_tests: bool = False, ignore_dirty: str | None = None) -> dict:
    from src.gates.gates import check_approval
    state = load_state()
    gates = {}
    for g in sorted((ROOT / "approvals").glob("*.yaml")):
        r = check_approval(g.relative_to(ROOT).as_posix(), remote=False)
        gates[g.name] = "passed-local" if r.passed else "not passed: " + "; ".join(r.reasons)
    ledger = ROOT / "logs/ledger.csv"
    rows = list(csv.DictReader(open(ledger))) if ledger.exists() else []
    from src.ingestion.guard import check_catalog
    cat = check_catalog()
    d = {"head": head_sha()[:12], "dirty_tree": _dirty(ignore_dirty), "state": state, "approvals": gates,
         "cards": len(card_paths()), "registry_rows": max(0, sum(1 for _ in open(ROOT / "hypotheses/registry.csv")) - 1),
         "catalog_entries": len(cat), "catalog_ingestible": sum(v == "ok" for v in cat.values()),
         "agent_templates": len(list((ROOT / ".claude/agents").glob("*.md"))),
         "checker_templates": len(list((ROOT / "templates").glob("*.md"))) - 1,
         "ledger_rows": len(rows),
         "ledger_tokens": sum(int(r["total_tokens"] or 0) for r in rows),
         "ledger_cost_usd_reported": sum(float(r["cost_usd"]) for r in rows if r.get("cost_usd")),
         "ledger_rows_without_cost": sum(1 for r in rows if not r.get("cost_usd"))}
    if run_tests:
        d["tests"] = _pytest_summary()
    return d


def cmd_status(args) -> int:
    print(json.dumps(status_dict(run_tests=args.tests), indent=2, default=str))
    return 0


def cmd_checkpoint(args) -> int:
    """Write the conductor-owned section of reports/CHECKPOINT_<n>.md, keeping any director narrative."""
    n = args.n
    path = ROOT / f"reports/CHECKPOINT_{n}.md"
    d = status_dict(run_tests=True, ignore_dirty=f"reports/CHECKPOINT_{n}.md")
    lines = ["<!-- conductor:start -->", f"## Conductor record (generated by `lab checkpoint {n}`)", "",
             f"- Commit: `{d['head']}`; uncommitted changes other than this file: {d['dirty_tree']}",
             f"- Wave state: `{json.dumps(d['state']['wave_status'])}`; gates passed: `{d['state']['gates_passed']}`",
             f"- Trial count: {d['state']['trial_count']}; holdout ingested: {d['state']['holdout']['ingested']}",
             f"- Cards: {d['cards']}; registry rows: {d['registry_rows']}",
             f"- Catalog: {d['catalog_entries']} candidate entries, {d['catalog_ingestible']} ingestible (all others refused until license, terms and redistribution are filled)",
             f"- Agent definitions: {d['agent_templates']}; checker templates: {d['checker_templates']}",
             f"- Test suite: `{d['tests']}`",
             f"- Ledger: {d['ledger_rows']} rows, {d['ledger_tokens']} tokens; cost reported for {d['ledger_rows'] - d['ledger_rows_without_cost']} rows (USD {d['ledger_cost_usd_reported']:.2f}); {d['ledger_rows_without_cost']} rows have no cost because the platform did not report it",
             ""]
    lines += _render_verification() + _render_facts() + ["<!-- conductor:end -->"]
    block = "\n".join(lines)
    if path.exists():
        text = path.read_text()
        text = re.sub(r"<!-- conductor:start -->.*?<!-- conductor:end -->", lambda _: block, text, flags=re.S) \
            if "<!-- conductor:start -->" in text else text + "\n" + block + "\n"
    else:
        text = f"# CHECKPOINT {n}\n\n" + block + "\n"
    path.write_text(text)
    print(f"wrote conductor section of {path.relative_to(ROOT)}")
    return 0


def _render_verification() -> list[str]:
    p = ROOT / "reports/platform_verification.yaml"
    if not p.exists():
        return []
    v = yaml.safe_load(p.read_text())
    out = ["### Platform verification (spec §4.7), from reports/platform_verification.yaml", "",
           "| # | Check | Result | Evidence | Fallback or next step |", "|---|---|---|---|---|"]
    for c in v["checks"]:
        out.append(f"| {c['id']} | {c['check']} | **{c['result']}** | {c['evidence'].strip()} | {c.get('fallback') or ''} |")
    out += ["", "Pilot measurements (from the subagent tool's own usage report):", "",
            "| Pilot | Model | Effort | Wall clock (s) | Tokens | Tool calls | Outcome |", "|---|---|---|---|---|---|---|"]
    for pl in v["pilots"]:
        out.append(f"| {pl['name']} | {pl['model']} | {pl['effort']} | {pl['duration_ms'] / 1000:.0f} | {pl['tokens']} | {pl['tool_uses']} | {pl['outcome']} |")
    return out + [""]


def _render_facts() -> list[str]:
    p = ROOT / "research/regime/FACTS.yaml"
    if not p.exists():
        return []
    facts = yaml.safe_load(p.read_text())["facts"]
    out = ["### Current-regime facts (research/regime/FACTS.yaml)", "",
           "| Fact | Value (as published) | Refers to | Source | Verification |", "|---|---|---|---|---|"]
    for f in facts:
        out.append(f"| {f['name']} | {f['value']} | {f['refers_to']} | [{f['source_label']}]({f['url']}) | {f['verification']} |")
    return out + [""]


def cmd_ledger_add(args) -> int:
    from src.llm_call import append_ledger
    append_ledger(wave=args.wave, role=args.role, model=args.model, source=args.source, agent_ref=args.agent_ref,
                  total_tokens=args.tokens, duration_s=args.duration_s, cost_usd=args.cost_usd, note=args.note)
    print("ledger row appended")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="lab", description=__doc__)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("status"); s.add_argument("--tests", action="store_true"); s.set_defaults(fn=cmd_status)
    s = sp.add_parser("validate"); s.add_argument("paths", nargs="*"); s.add_argument("--citations", action="store_true", help="also require observed evidence URLs to be in data/verified_sources.csv (Wave 3 onward)"); s.set_defaults(fn=cmd_validate)
    s = sp.add_parser("index"); s.set_defaults(fn=cmd_index)
    s = sp.add_parser("gate"); s.add_argument("target"); s.add_argument("--local-only", action="store_true"); s.set_defaults(fn=cmd_gate)
    s = sp.add_parser("wave-start"); s.add_argument("wave"); s.add_argument("--allow-local-approval", action="store_true"); s.set_defaults(fn=cmd_wave_start)
    s = sp.add_parser("rank"); s.add_argument("--top", type=int, default=8); s.set_defaults(fn=cmd_rank)
    s = sp.add_parser("archive"); s.add_argument("--domain"); s.set_defaults(fn=cmd_archive)
    s = sp.add_parser("wave-done"); s.add_argument("wave"); s.set_defaults(fn=cmd_wave_done)
    s = sp.add_parser("brief"); s.add_argument("role"); s.add_argument("--template"); s.set_defaults(fn=cmd_brief)
    s = sp.add_parser("check-paths"); s.add_argument("--base", default="origin/main"); s.add_argument("--role"); s.set_defaults(fn=cmd_check_paths)
    s = sp.add_parser("catalog"); s.set_defaults(fn=cmd_catalog)
    s = sp.add_parser("lint"); s.add_argument("path"); s.add_argument("--section"); s.set_defaults(fn=cmd_lint)
    s = sp.add_parser("checkpoint"); s.add_argument("n"); s.set_defaults(fn=cmd_checkpoint)
    s = sp.add_parser("ledger-add")
    for a in ("wave", "role", "model", "source", "agent_ref", "note"):
        s.add_argument(f"--{a.replace('_', '-')}", dest=a)
    s.add_argument("--tokens", type=int); s.add_argument("--duration-s", type=float); s.add_argument("--cost-usd", type=float)
    s.set_defaults(fn=cmd_ledger_add)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
