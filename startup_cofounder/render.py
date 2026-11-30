"""One entry point for turning assessment data into the report model and its Markdown.

Saved runs without question data are re-rendered from their saved evidence (no new searches; no model calls unless
an extraction function is passed).
"""
from __future__ import annotations

from typing import Callable, Optional, Tuple

from . import memo, report


def model_for(data: dict, extract_fn: Optional[Callable] = None) -> dict:
    if data.get("report_schema") == report.SCHEMA and data.get("report") and extract_fn is None:
        return data["report"]
    return report.build(data, regenerated=not data.get("v4"), extract_fn=extract_fn,
                           illustrative=bool((data.get("v4") or {}).get("illustrative_projection")))


def render(model: dict, data: dict) -> Tuple[str, str]:
    """(decision memo, evidence appendix)."""
    return memo.render_memo(model), memo.render_appendix(model, data)
