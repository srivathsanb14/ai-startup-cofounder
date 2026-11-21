"""Run-time and token metrics for Ach check-in questions: how many tokens, how long, which model(s).

Built from OpenAICompatLLM.stats (estimates + optional server usage) and wall-clock elapsed time.
GPU residency is not measured inside the Python process; see scripts/bench_models.py for lab GPUs.
"""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional


def _sum_field(llm: Mapping[str, Mapping[str, Any]], field: str) -> float:
    return float(sum(float(v.get(field) or 0) for v in llm.values()))


def summarize(run_info: Optional[Mapping[str, Any]] = None, *,
              llm_stats: Optional[Mapping[str, Mapping[str, Any]]] = None,
              elapsed_s: Optional[float] = None,
              models: Optional[Mapping[str, str]] = None) -> dict:
    """Compact metrics block for assessment.run_info['metrics'] and the appendix."""
    ri = dict(run_info or {})
    llm = dict(llm_stats if llm_stats is not None else ri.get("llm") or {})
    elapsed = elapsed_s if elapsed_s is not None else ri.get("elapsed_s")
    models = dict(models if models is not None else ri.get("models") or {})

    prompt_est = int(_sum_field(llm, "prompt_tokens_est"))
    if not prompt_est:
        # older runs only tracked the max prompt size
        prompt_est = int(_sum_field(llm, "max_prompt_tokens_est"))
    reply_est = int(_sum_field(llm, "reply_tokens_est"))
    prompt_api = int(_sum_field(llm, "prompt_tokens_api"))
    completion_api = int(_sum_field(llm, "completion_tokens_api"))
    llm_seconds = round(_sum_field(llm, "seconds"), 2)
    calls = int(_sum_field(llm, "calls"))

    dual = bool(models.get("main") and models.get("fast") and models["main"] != models["fast"])
    return {
        "elapsed_s": elapsed,
        "llm_seconds": llm_seconds,
        "llm_share_of_wall": (round(llm_seconds / elapsed, 3) if elapsed and elapsed > 0 else None),
        "calls": calls,
        "prompt_tokens_est": prompt_est,
        "reply_tokens_est": reply_est,
        "total_tokens_est": prompt_est + reply_est,
        "prompt_tokens_api": prompt_api or None,
        "completion_tokens_api": completion_api or None,
        "total_tokens_api": (prompt_api + completion_api) if (prompt_api or completion_api) else None,
        "max_prompt_tokens_est": int(_sum_field(llm, "max_prompt_tokens_est")),
        "over_context": int(_sum_field(llm, "over_context")),
        "incomplete": int(_sum_field(llm, "incomplete")),
        "errors": int(_sum_field(llm, "errors")),
        "models": models,
        "dual_model": dual,
        "orchestrator": "custom_python_pipeline",  # not LangChain / LangGraph
        "note": ("Token counts marked _est are character-based (~3.2 chars/token). "
                 "_api values appear only when the model server returns usage. "
                 "GPU VRAM/utilization is measured separately with scripts/bench_models.py."),
        "by_client": {name: {
            "calls": v.get("calls", 0),
            "seconds": round(float(v.get("seconds") or 0), 2),
            "prompt_tokens_est": v.get("prompt_tokens_est", 0),
            "reply_tokens_est": v.get("reply_tokens_est", 0),
            "max_prompt_tokens_est": v.get("max_prompt_tokens_est", 0),
            "prompt_tokens_api": v.get("prompt_tokens_api") or None,
            "completion_tokens_api": v.get("completion_tokens_api") or None,
            "by_role": v.get("by_role") or {},
        } for name, v in llm.items()},
    }
