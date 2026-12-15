"""The single wrapper for every direct model call made by code (spec section 10).

Logs model ID, effort, prompt-file hash, input hashes, raw response, token usage and cost to logs/llm.jsonl,
caches by request hash under logs/llm_cache/, and appends to logs/ledger.csv. Requires ANTHROPIC_API_KEY in
.env (not available in the Wave 0 environment; see reports/platform_verification.yaml).
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "logs/llm_cache"
# USD per million tokens. UNVERIFIED placeholders: fill from the current pricing page before any paid run.
PRICES: dict[str, tuple[float | None, float | None]] = {
    "claude-fable-5-2": (None, None),
    "claude-opus-5-5": (None, None),
}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def llm_call(*, role: str, model: str, effort: str, prompt_file: str, inputs: dict[str, str],
             max_tokens: int = 8000, client=None) -> dict:
    prompt_text = (ROOT / prompt_file).read_text()
    content = prompt_text.format(**inputs)
    request = {"model": model, "effort": effort, "max_tokens": max_tokens, "content": content}
    rhash = _sha(json.dumps(request, sort_keys=True).encode())
    CACHE.mkdir(parents=True, exist_ok=True)
    cpath = CACHE / f"{rhash}.json"
    if cpath.exists():
        resp = json.loads(cpath.read_text())
        cached = True
    else:
        if client is None:
            if not os.environ.get("ANTHROPIC_API_KEY"):
                raise RuntimeError("ANTHROPIC_API_KEY not set; direct model calls are unavailable")
            import anthropic
            client = anthropic.Anthropic()
        t0 = time.time()
        msg = client.messages.create(model=model, max_tokens=max_tokens,
                                     messages=[{"role": "user", "content": content}],
                                     extra_body={"output_config": {"effort": effort}})
        resp = json.loads(msg.model_dump_json()) if hasattr(msg, "model_dump_json") else dict(msg)
        resp["_duration_s"] = round(time.time() - t0, 3)
        cpath.write_text(json.dumps(resp))
        cached = False
    usage = resp.get("usage", {}) or {}
    pin, pout = PRICES.get(model, (None, None))
    cost = None
    if pin is not None and pout is not None:
        cost = (usage.get("input_tokens", 0) * pin + usage.get("output_tokens", 0) * pout) / 1e6
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "role": role, "model": model, "effort": effort,
           "prompt_file": prompt_file, "prompt_sha256": _sha(prompt_text.encode()),
           "input_sha256": {k: _sha(v.encode()) for k, v in inputs.items()}, "request_sha256": rhash,
           "cached": cached, "usage": usage, "cost_usd": cost, "response": resp}
    (ROOT / "logs").mkdir(exist_ok=True)
    with open(ROOT / "logs/llm.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    if not cached:
        append_ledger(role=role, model=model, source="llm_call", input_tokens=usage.get("input_tokens"),
                      output_tokens=usage.get("output_tokens"), duration_s=resp.get("_duration_s"), cost_usd=cost)
    return resp


LEDGER_FIELDS = ["ts", "wave", "role", "model", "source", "agent_ref", "input_tokens", "output_tokens",
                 "total_tokens", "duration_s", "cost_usd", "note"]


def append_ledger(**row) -> None:
    path = ROOT / "logs/ledger.csv"
    new = not path.exists()
    row.setdefault("ts", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LEDGER_FIELDS)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k) for k in LEDGER_FIELDS})
