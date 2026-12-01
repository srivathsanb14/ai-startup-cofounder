"""Decision-driven research planning: spend the research budget where it can change the verdict.

The verdict (synthesis.verdict) is a deterministic function of the evidence level of a few decisive assumptions
(problem, switching, cold start, payment, market size) plus the cross-checks and economics. That makes it possible to
ask, before and during research, *which unknown matters*:

    pivotality(h) = share of the possible outcomes of the OTHER unresolved decisive assumptions in which
                    resolving h one way (supported) or the other (contradicted) gives a different verdict.

This is the Banzhaf index of each assumption over the verdict rule. An assumption whose answer cannot change the
decision gets 0; one that decides the verdict on its own gets 1. Questions are ranked by the pivotality of the
assumptions they inform (importance breaks ties), re-ranked after every answer, and the same scores choose which
questions get repaired, red-teamed and sampled for consistency.

Everything here is code: the model is never asked what to research next, only to read evidence.
"""
from __future__ import annotations

import copy
import itertools
import re
from typing import Dict, List, Optional, Sequence

from . import economics, synthesis

DECISIVE = ("H-D1", "H-D2", "H-D3", "H-V1", "H-V2")
RESOLVED = ("supported", "contradicted", "mixed")
FREE_RX = re.compile(r"\bfree\b", re.I)


def light_rows(comps_raw: Sequence[dict]) -> List[dict]:
    """Competitor rows good enough for the cross-checks during the run (the report rebuilds them in full)."""
    rows = []
    for c in comps_raw or []:
        if not isinstance(c, dict) or not c.get("name"):
            continue
        pricing = str(c.get("pricing") or "")
        rows.append({"name": c["name"], "verified": c.get("verified") is True, "relation": c.get("relation"),
                     "free": bool(FREE_RX.search(pricing)), "monthly": economics.prices_in(pricing)})
    return rows


def snapshot(brief, results: Dict[str, dict], comps_raw: Sequence[dict]) -> dict:
    """Levels, checks, economics and verdict from the answers so far."""
    rows = light_rows(comps_raw)
    paid = [r for r in rows if r["verified"] and r["relation"] in ("direct", "substitute") and r["monthly"]]
    econ = economics.build(brief, [], [dict(r, source="") for r in paid], None,
                           [r["name"] for r in rows if r["verified"] and r["free"]])
    levels = synthesis.hypothesis_levels(brief.hypotheses, results)
    checks = synthesis.cross_checks(brief, results, levels, rows, econ)
    return {"levels": levels, "checks": checks, "econ": econ,
            "verdict": synthesis.verdict(brief, levels, checks, econ)["verdict"]}


def _with(levels: Dict[str, dict], econ: dict, assign: Dict[str, str]):
    lv, ec = copy.deepcopy(levels), dict(econ)
    for h, level in assign.items():
        if h == "H-V2":  # market size enters the verdict through the economics' market check
            ec["market_check"] = None if level != "supported" and level != "contradicted" else (
                {"share_needed": 0.01} if level == "supported" else {"share_needed": 0.5})
            continue
        lv.setdefault(h, {"level": "none", "supporting": 0, "contradicting": 0, "neutral": 0, "finding_ids": []})
        lv[h] = dict(lv[h], level=level, contradicting=2 if level == "contradicted" else 0,
                     supporting=1 if level == "supported" else 0)
    return lv, ec


def pivotality(brief, snap: dict) -> Dict[str, float]:
    """Banzhaf-style influence of each decisive assumption on the verdict, given what is already resolved."""
    present = [h.id for h in brief.hypotheses if h.id in DECISIVE]
    levels, econ, checks = snap["levels"], snap["econ"], snap["checks"]
    open_ = [h for h in present if levels.get(h, {}).get("level", "none") not in RESOLVED]
    scores: Dict[str, float] = {}
    for h in present:
        others = [x for x in open_ if x != h]
        flips = total = 0
        for combo in itertools.product(("supported", "contradicted"), repeat=len(others)):
            base = dict(zip(others, combo))
            out = set()
            for level in ("supported", "contradicted"):
                lv, ec = _with(levels, econ, dict(base, **{h: level}))
                out.add(synthesis.verdict(brief, lv, checks, ec)["verdict"])
            flips += len(out) > 1
            total += 1
        resolved = levels.get(h, {}).get("level", "none") in RESOLVED
        scores[h] = round((flips / total if total else 0.0) * (0.3 if resolved else 1.0), 3)
    return scores


def question_scores(brief, questions: Sequence, piv: Dict[str, float]) -> Dict[str, float]:
    imp = {h.id: h.importance for h in brief.hypotheses}
    out = {}
    for q in questions:
        hs = list(q.hypotheses) if hasattr(q, "hypotheses") else list(q.get("hypotheses") or [])
        vals = [piv.get(h, 0.0) for h in hs] or [0.0]
        # strongest decisive link first; a question focused on that assumption beats one that only touches it
        out[q.id if hasattr(q, "id") else q["id"]] = round(max(vals) * 10 + sum(vals) / len(vals) * 2
                                                            + max([imp.get(h, 1) for h in hs] or [1]) * 0.1, 3)
    return out


def next_question(brief, remaining: Sequence, piv: Dict[str, float]):
    """The remaining question with the highest decision value (catalogue order breaks ties)."""
    scores = question_scores(brief, remaining, piv)
    return max(remaining, key=lambda q: (scores[q.id], -list(remaining).index(q)))


def can_change_verdict(q, piv: Dict[str, float]) -> bool:
    return any(piv.get(h, 0.0) > 0 for h in q.hypotheses)


def decisive_hypotheses(brief, piv: Dict[str, float], k: int) -> List[str]:
    imp = {h.id: h.importance for h in brief.hypotheses}
    ranked = sorted((h for h in piv if piv[h] > 0), key=lambda h: (-piv[h], -imp.get(h, 1), h))
    return ranked[:k]


def questions_for(brief, hyp_ids: Sequence[str], questions: Sequence) -> List[str]:
    """Question ids that inform the given hypotheses, in hypothesis order, without repeats."""
    out: List[str] = []
    by_id = {h.id: h for h in brief.hypotheses}
    known = {q.id for q in questions}
    for hid in hyp_ids:
        for qid in getattr(by_id.get(hid), "questions", []) or []:
            if qid in known and qid not in out:
                out.append(qid)
    return out


def describe(piv: Dict[str, float]) -> str:
    return ", ".join("%s %.2f" % (h, v) for h, v in sorted(piv.items(), key=lambda x: -x[1])) or "none"


def stable(piv: Dict[str, float]) -> bool:
    return not any(v > 0 for v in piv.values())


def trace_entry(step: int, qid: Optional[str], snap: dict, piv: Dict[str, float], skipped: Sequence[str] = ()) -> dict:
    return {"type": "decision", "step": step, "asked": qid, "verdict_now": snap["verdict"],
            "pivotality": piv, "levels": {h: v.get("level") for h, v in snap["levels"].items()},
            "skipped": list(skipped)}
