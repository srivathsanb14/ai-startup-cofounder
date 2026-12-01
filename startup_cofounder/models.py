"""Open-weight models the pipeline can run, for comparisons on a bigger machine.

Every entry is an Ollama tag; any of them works as LLM_MODEL, SECOND_JUDGE_MODEL or ESCALATE_MODEL. Download sizes
are from the Ollama registry (4-bit quantised, Q4_K_M unless noted); memory needed is roughly the download size plus
1-2 GB for a 4,096-token context. Pull with `ollama pull <tag>`, or let `scripts/compare_models.py --pull` do it.

Licences differ: check each model's terms before commercial use.
"""
from __future__ import annotations

from typing import Dict, List

MODELS: List[Dict[str, object]] = [
    {"tag": "qwen2.5:3b-instruct", "family": "Qwen 2.5", "maker": "Alibaba", "params_b": 3, "download_gb": 1.93,
     "licence": "Qwen Research", "note": "the ablation's small model"},
    {"tag": "qwen2.5:7b-instruct", "family": "Qwen 2.5", "maker": "Alibaba", "params_b": 7, "download_gb": 4.68,
     "licence": "Apache 2.0", "note": "default"},
    {"tag": "qwen2.5:14b-instruct", "family": "Qwen 2.5", "maker": "Alibaba", "params_b": 14, "download_gb": 8.99,
     "licence": "Apache 2.0", "note": "second judge; needs ~11 GB"},
    {"tag": "qwen3:8b", "family": "Qwen 3", "maker": "Alibaba", "params_b": 8, "download_gb": 5.23,
     "licence": "Apache 2.0", "note": "newer Qwen generation"},
    {"tag": "llama3.2:3b", "family": "Llama 3.2", "maker": "Meta", "params_b": 3, "download_gb": 2.02,
     "licence": "Llama Community", "note": "small, other family"},
    {"tag": "llama3.1:8b", "family": "Llama 3.1", "maker": "Meta", "params_b": 8, "download_gb": 4.92,
     "licence": "Llama Community", "note": "cross-family second judge"},
    {"tag": "mistral:7b", "family": "Mistral", "maker": "Mistral AI", "params_b": 7, "download_gb": 4.37,
     "licence": "Apache 2.0", "note": "same size as the default, other family"},
    {"tag": "gemma2:9b", "family": "Gemma 2", "maker": "Google", "params_b": 9, "download_gb": 5.44,
     "licence": "Gemma Terms", "note": ""},
    {"tag": "gemma3:12b", "family": "Gemma 3", "maker": "Google", "params_b": 12, "download_gb": 8.16,
     "licence": "Gemma Terms", "note": "needs ~10 GB"},
    {"tag": "phi4-mini", "family": "Phi-4", "maker": "Microsoft", "params_b": 3.8, "download_gb": 2.49,
     "licence": "MIT", "note": "small"},
    {"tag": "granite3.3:8b", "family": "Granite 3.3", "maker": "IBM", "params_b": 8, "download_gb": 4.94,
     "licence": "Apache 2.0", "note": ""},
    {"tag": "olmo2:7b", "family": "OLMo 2", "maker": "Allen AI", "params_b": 7, "download_gb": 4.47,
     "licence": "Apache 2.0", "note": "fully open (data and code)"},
]

SETS = {
    "local": ["qwen2.5:7b-instruct", "qwen2.5:14b-instruct"],
    "sizes": ["qwen2.5:3b-instruct", "qwen2.5:7b-instruct", "qwen2.5:14b-instruct"],
    "families": ["qwen2.5:7b-instruct", "llama3.1:8b", "mistral:7b", "gemma2:9b", "qwen3:8b", "granite3.3:8b",
                 "olmo2:7b"],
    "small": ["qwen2.5:3b-instruct", "llama3.2:3b", "phi4-mini"],
    "all": [m["tag"] for m in MODELS],
}


def info(tag: str) -> Dict[str, object]:
    return next((m for m in MODELS if m["tag"] == tag), {"tag": tag, "family": "?", "maker": "?", "params_b": None,
                                                          "download_gb": None, "licence": "?", "note": "not catalogued"})


def resolve(names: List[str]) -> List[str]:
    """Expand set names (local, sizes, families, small, all) and keep explicit tags, without repeats."""
    out: List[str] = []
    for n in names:
        for tag in SETS.get(n, [n]):
            if tag not in out:
                out.append(tag)
    return out
