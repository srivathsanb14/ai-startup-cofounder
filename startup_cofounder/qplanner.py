"""Question planner: the model writes the research questions for THIS idea; code checks them.

The catalogue in questions.py is a safety net, not the plan. The planner agent reads the founder's brief and the
assumptions map and writes, for each assumption, the questions an analyst should answer: in the idea's own terms
(climbers, gyms and belay partners, not "customers" and "venues"), each with web searches for it and one looking for
evidence against it. It may also add questions the catalogue does not have.

Code then decides what is used:

* a question must name an assumption that exists, be a real question (8-40 words, ends with "?") and come with at
  least one usable search (2-8 keywords, not a question, no URLs or control characters, not repeated); a rewrite keeps
  the draft's number of searches, its proven searches first, so the run's search budget does not grow;
* a rewritten question keeps the checking rules of the catalogue question it replaces (preferred source types, what
  a finding must mention, whether it must be local), because those rules belong to the assumption, not the wording;
* a new question gets the rules of its assumption's main catalogue question;
* every decisive assumption keeps at least one question; anything the model leaves out or gets wrong falls back to
  the catalogue, so a failed planner call costs nothing but specificity.

Each question records where it came from: "model" (new), "model-rewritten" or "catalogue".
"""
from __future__ import annotations

import copy
import re
from typing import List, Optional, Sequence, Tuple

from .relevance import terms

PLAN_SCHEMA = {"type": "object", "properties": {"questions": {"type": "array", "items": {"type": "object",
               "properties": {"replaces": {"type": "string"}, "hypothesis": {"type": "string"},
                              "question": {"type": "string"}, "searches": {"type": "array", "items": {"type": "string"}},
                              "search_against": {"type": "string"}},
               "required": ["hypothesis", "question", "searches"]}}}, "required": ["questions"]}
PLAN_TEXT = ('{"questions": [{"replaces": "<catalogue id it improves, e.g. Q-C1, or NEW>", "hypothesis": "<H-.. id>", '
             '"question": "<one specific question in the idea\'s own terms>", "searches": ["<web search>", '
             '"<web search>"], "search_against": "<a search that would find evidence AGAINST the assumption>"}]}')
PLAN_MISSION = ("You plan desk research for a founder. For the ASSUMPTIONS below, write the questions an analyst should "
                "answer to test them, one thing per question, in the idea's own words (its real customers, places and activities). Improve "
                "every DRAFT question (set replaces to its id, e.g. Q-C1) and add at most 3 NEW ones that matter "
                "for this idea. Each question needs two web searches of 3-8 keywords, typed the way a person searches "
                "(not questions), that would find people's own discussions, counts or prices, and one such search "
                "that would find evidence against the assumption. At most 14 "
                "questions. Do not answer the questions.")
MAX_NEW = 3
URL_RX = re.compile(r"https?://|[;|`$<>{}\\]")


def prompt(brief, catalogue: Sequence) -> Tuple[str, str]:
    hyps = "\n".join("%s (%s, importance %d): %s" % (h.id, h.category, h.importance, h.statement)
                     for h in brief.hypotheses)
    draft = "\n".join("%s [%s]: %s" % (q.id, ", ".join(q.hypotheses), q.text) for q in catalogue)
    system = "ROLE: qplanner\n%s\nReply with ONE JSON object:\n%s" % (PLAN_MISSION, PLAN_TEXT)
    user = "%s\nASSUMPTIONS:\n%s\nDRAFT QUESTIONS:\n%s\n" % (brief.context(), hyps, draft)
    return system, user


QUESTION_RX = re.compile(r"^(how|what|which|who|why|when|where|is|are|do|does|can|should)\b|\?$", re.I)


def _query(text) -> Optional[str]:
    """A usable web search: 2-8 words like a person types them, not a sentence or a question."""
    q = " ".join(str(text or "").split()).strip(" .")
    if not (3 <= len(q) <= 80) or URL_RX.search(q) or not terms(q) or QUESTION_RX.search(q) \
            or not 2 <= len(q.split()) <= 8:
        return None
    return q


TWO_PART = re.compile(r",? and (what|how|which|who|why|can|could|are|is|do|does|would|will)\b", re.I)


def _question_ok(text: str) -> bool:
    """One question of 8-30 words: a two-part question ("..., and how large is ...?") is usually judged
    unanswered when the evidence covers only one part."""
    words = len(text.split())
    return 8 <= words <= 30 and text.rstrip().endswith("?") and text.count("?") == 1 and not TWO_PART.search(text)


def merge(brief, catalogue: Sequence, raw: Optional[dict], max_new: int = MAX_NEW) -> Tuple[List, dict]:
    """Return (questions to research, log). Never fewer assumptions covered than the catalogue."""
    qs = [copy.deepcopy(q) for q in catalogue]
    by_id = {q.id: q for q in qs}
    for q in qs:
        q.origin = getattr(q, "origin", "catalogue") or "catalogue"  # a second pass keeps earlier rewrites
    hyp_ids = {h.id for h in brief.hypotheses}
    log = {"proposed": 0, "rewritten": [], "added": [], "rejected": []}
    items = (raw or {}).get("questions") if isinstance((raw or {}).get("questions"), list) else []
    seen_queries = set()
    common = terms(" ".join([brief.target_customer, brief.geography, brief.category, brief.product]))
    valid = []
    for it in items[:16]:
        if not isinstance(it, dict):
            continue
        log["proposed"] += 1
        text = " ".join(str(it.get("question", "")).split())
        two = TWO_PART.search(text)
        if two:  # keep the model's first question and drop the tacked-on second part ("..., and what ...?")
            text = text[:two.start()].rstrip(" ,;") + "?"
            log["trimmed"] = log.get("trimmed", 0) + 1
        hid = str(it.get("hypothesis", "")).strip().upper()
        queries = []
        for s_ in it.get("searches") or []:
            q = _query(s_)
            if q and q.lower() not in seen_queries:
                queries.append(q)
                seen_queries.add(q.lower())
        why = ("unknown assumption %s" % hid if hid not in hyp_ids else
               "not a single question of 8-30 words" if not _question_ok(text) else
               "no usable search (2-8 keywords, not a question)" if not queries else "")
        if why:
            log["rejected"].append({"question": text[:120], "reason": why})
            continue
        valid.append({"text": text, "hid": hid, "queries": queries, "against": _query(it.get("search_against")),
                      "target": str(it.get("replaces", "")).strip().upper()})

    def score(v, q):
        # the draft whose main assumption it is, then shared distinctive words (words every question has don't count)
        shared = (terms(v["text"]) - common) & (terms(q.text + " " + " ".join(q.keywords)) - common)
        return 2 * (q.hypotheses[0] == v["hid"]) + len(shared) + 0.5 * (len(q.hypotheses) == 1)

    assign = {}
    for i, v in enumerate(valid):  # explicit, valid "replaces" first
        if v["target"] in by_id and v["target"] not in assign.values() and v["hid"] in by_id[v["target"]].hypotheses \
                and by_id[v["target"]].origin == "catalogue":
            assign[i] = v["target"]
    pairs = sorted(((score(v, q), i, q.id) for i, v in enumerate(valid) if i not in assign
                    for q in qs if v["hid"] in q.hypotheses and q.origin == "catalogue"), key=lambda x: -x[0])
    for sc, i, qid in pairs:  # then the best remaining matches, one question per draft
        if i not in assign and qid not in assign.values():
            assign[i] = qid
    new_n = 0
    for i, v in enumerate(valid):
        if i in assign:
            base = by_id[assign[i]]
            base.text = v["text"]
            # same number of searches as the draft (the run's search budget is shared): the draft's proven searches
            # first, then the model's idea-specific one; the draft's search against the idea stays
            n_q = max(1, len(base.queries))
            base.queries = (list(base.queries)[:max(1, n_q - 1)] + [("web_search", v["queries"][0])])[:n_q]
            base.keywords = sorted(set(base.keywords) | (terms(v["text"]) & terms(" ".join(v["queries"]))))[:20]
            base.origin = "model-rewritten"
            log["rewritten"].append(base.id)
            continue
        if new_n >= max_new:
            log["rejected"].append({"question": v["text"][:120], "reason": "more than %d new questions" % max_new})
            continue
        model_q = next((q for q in catalogue if v["hid"] in q.hypotheses), None)
        if model_q is None:  # an assumption without a template (the founder's own): rules of the same kind
            kind = next((h.category for h in brief.hypotheses if h.id == v["hid"]), "desirability")
            main = {"desirability": "H-D1", "viability": "H-V1", "feasibility": "H-F1"}.get(kind, "H-D1")
            model_q = next((q for q in catalogue if main in q.hypotheses), None)
        if model_q is None:
            log["rejected"].append({"question": v["text"][:120], "reason": "no catalogue rules for %s" % v["hid"]})
            continue
        new_n += 1
        nq = copy.deepcopy(model_q)
        nq.id = next("Q-N%d" % k for k in range(1, 99) if "Q-N%d" % k not in by_id)
        by_id[nq.id] = nq
        nq.text, nq.hypotheses = v["text"], [v["hid"]]
        nq.queries = [("web_search", q) for q in v["queries"][:3]]
        nq.disconfirm = [("web_search", v["against"])] if v["against"] else []
        nq.keywords = sorted(terms(v["text"]) | terms(" ".join(v["queries"])))[:20]
        nq.origin = "model"
        qs.append(nq)
        for h in brief.hypotheses:
            if h.id == v["hid"] and nq.id not in h.questions:
                h.questions.append(nq.id)
        log["added"].append(nq.id)
    log["questions"] = len(qs)
    return qs, log


def leftovers(qs: Sequence) -> List:
    """Catalogue questions the planner has not rewritten yet (sent back for a second, narrower pass)."""
    return [q for q in qs if getattr(q, "origin", "catalogue") == "catalogue"]
