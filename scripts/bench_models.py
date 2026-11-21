#!/usr/bin/env python3
"""Time isolated chat completions and (for Ollama) report loaded VRAM — for Ach's GPU / model questions.

Does not run the full pipeline. Use this on lab GPUs to compare Qwen 7B vs 14B (or any OpenAI-compatible model)
before a long assessment.

    .venv/bin/python scripts/bench_models.py
    .venv/bin/python scripts/bench_models.py --models qwen2.5:7b-instruct qwen2.5:14b-instruct
    .venv/bin/python scripts/bench_models.py --base-url http://localhost:8000/v1 --models my-grok-proxy

Prints wall seconds, optional usage tokens, and Ollama /api/ps memory when the host looks like Ollama.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request


PROMPT = (
    "ROLE: analyst\nReturn one JSON object only: "
    '{"status":"insufficient","findings":[{"claim":"no evidence","kind":"estimate","source_ids":[]}]}'
)
USER = "Question: What is a typical seed round for a B2B SaaS tool? Evidence: (none)."


def _post(url: str, payload: dict, api_key: str, timeout: int) -> dict:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + api_key}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def _ollama_ps(host: str) -> list:
    try:
        with urllib.request.urlopen(host.rstrip("/") + "/api/ps", timeout=5) as resp:
            return json.loads(resp.read().decode()).get("models") or []
    except Exception:
        return []


def bench_one(base_url: str, model: str, api_key: str, timeout: int, max_tokens: int) -> dict:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": USER}],
        "temperature": 0.2,
        "max_tokens": max_tokens,
        "stream": False,
    }
    t0 = time.monotonic()
    body = _post(url, payload, api_key, timeout)
    elapsed = time.monotonic() - t0
    usage = body.get("usage") or {}
    content = (((body.get("choices") or [{}])[0].get("message") or {}).get("content")) or ""
    return {
        "model": model,
        "wall_s": round(elapsed, 2),
        "prompt_tokens_api": usage.get("prompt_tokens"),
        "completion_tokens_api": usage.get("completion_tokens"),
        "reply_chars": len(content),
        "finish_reason": ((body.get("choices") or [{}])[0].get("finish_reason")),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-url", default=os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1"))
    p.add_argument("--api-key", default=os.environ.get("LLM_API_KEY", "ollama"))
    p.add_argument("--models", nargs="+",
                   default=[os.environ.get("LLM_MODEL", "qwen2.5:7b-instruct"), "qwen2.5:14b-instruct"])
    p.add_argument("--timeout", type=int, default=int(os.environ.get("LLM_TIMEOUT", "600")))
    p.add_argument("--max-tokens", type=int, default=256)
    p.add_argument("--warmup", action="store_true", help="send one tiny call per model before timing")
    args = p.parse_args()

    ollama_host = args.base_url.replace("/v1", "") if args.base_url.rstrip("/").endswith("/v1") else ""
    rows = []
    for model in args.models:
        if args.warmup:
            try:
                bench_one(args.base_url, model, args.api_key, args.timeout, 8)
            except Exception as exc:
                print("warmup failed for %s: %s" % (model, exc))
        try:
            row = bench_one(args.base_url, model, args.api_key, args.timeout, args.max_tokens)
        except Exception as exc:
            row = {"model": model, "error": str(exc)}
        if ollama_host:
            loaded = _ollama_ps(ollama_host)
            match = next((m for m in loaded if str(m.get("name", "")).startswith(model.split(":")[0])), {})
            if match:
                row["size_gb"] = round((match.get("size") or 0) / 1e9, 2)
                row["vram_gb"] = round((match.get("size_vram") or 0) / 1e9, 2)
                row["context_length"] = match.get("context_length")
        rows.append(row)
        print(json.dumps(row, indent=2))
    print("\nCopy wall_s / tokens into docs/progress/ach_checkin_todos.md lab table.")
    return 0 if all("error" not in r for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
