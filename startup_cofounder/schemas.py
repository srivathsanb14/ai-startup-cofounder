"""JSON Schemas used for constrained decoding (Ollama/vLLM `response_format: json_schema`).

They are deliberately loose (types and required keys only) so a small model is guided into the
right shape without being boxed into loops by overly strict grammars.
"""
from __future__ import annotations

STR = {"type": "string"}
STRS = {"type": "array", "items": STR}


def obj(props: dict, required=()) -> dict:
    return {"type": "object", "properties": props, "required": list(required)}


def arr(item: dict) -> dict:
    return {"type": "array", "items": item}


FINDINGS = arr(obj({"claim": STR, "kind": {"type": "string", "enum": ["fact", "estimate"]}, "source_ids": STRS},
                   ["claim", "kind", "source_ids"]))

COORDINATOR = obj({
    "idea_summary": STR, "category": STR, "problem": STR, "industry": STR, "search_keywords": STRS,
    "geography": STR, "payer": {"type": "string", "enum": ["consumer", "business"]}, "customer_type": STR,
    "tasks": obj({"competitor": STR}),
}, ["idea_summary", "category", "problem"])

CANDIDATES = obj({"candidates": arr(obj({"name": STR, "what_it_is": STR}, ["name"]))}, ["candidates"])

PROFILE = obj({
    "name": STR, "is_competitor": {"type": "boolean"}, "url": STR, "description": STR,
    "intended_customer": STR, "relation": {"type": "string", "enum": ["direct", "substitute", "adjacent", "irrelevant",
                                                                       "unresolved"]}, "pricing": STR, "strengths": STRS, "weaknesses": STRS,
    "verified_differences": STRS, "unknowns": STRS,
    "source_ids": STRS, "findings": FINDINGS,
    "kind": STR, "kind_quote": STR, "same_kind": {"type": "string", "enum": ["yes", "no", "unclear"]},
}, ["name", "description", "intended_customer", "relation", "pricing", "strengths", "weaknesses", "source_ids",
    "findings"])

COMPETITOR_SUMMARY = obj({"summary": STR, "differentiation": STR,
                          "differentiation_status": {"type": "string", "enum": ["established", "hypothesis"]},
                          "switch_reasons": STRS, "unknowns": STRS, "white_space": STR},
                         ["summary", "differentiation", "differentiation_status", "unknowns"])
