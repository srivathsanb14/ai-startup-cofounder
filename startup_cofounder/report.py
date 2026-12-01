"""report-v4: the decision model built from the question-driven agents.

Inputs (from a live run, `d["v4"]`): the idea brief, validated question findings, economics and synthesis.
For saved runs with no question data the same agents are re-run over the SAVED evidence only: no web access and,
by default, no model calls. In that mode each question gets the most relevant verbatim passages from the saved
sources ("evidence located; not analysed by a model"); passing `extract_fn` (e.g. the local Ollama model) lets the
analyst interpret the same saved evidence.

The competitor table is re-checked on the saved evidence (identity, relation, price), and every saved claim is
re-screened and re-validated (source type, independence) before the publication gate may use it.
"""
from __future__ import annotations

import re
from datetime import date
from typing import Callable, Dict, List, Optional

from . import claims as claimlib
from . import economics, identity, synthesis, validators
from .analyst import Analyst, packet
from .brief import IdeaBrief, build_brief
from .claims import is_question
from .evidence import ledger_from_sources
from .passages import rank
from .questions import catalog
from .relevance import RelevanceBook, ResearchFrame, terms
from .text import domain, short

SCHEMA = "report-v4"
PEOPLE_RX = re.compile(r"\b(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?\s?(?:k|thousand|million)?|\d{2,})(?:\s+[a-z-]+){0,3}?\s+"
                       r"(members|climbers|users|people|players|runners|customers|residents|students|"
                       r"participants|subscribers|businesses|shops|owners|households)\b", re.I)
FORUM_HOSTS = ("reddit.com", "facebook.com", "meetup.com", "mountainproject.com", "discord", "forum", "groups.")
FREE_RX = re.compile(r"^free\b|\bfree (basic|to use|tier|plan)|\bare all free|\bis free", re.I)
ORDER = {"direct": 0, "substitute": 1, "adjacent": 2}


def _cite(ids, text: str, src: Dict[str, dict], ledger, book, k: int = 2) -> List[dict]:
    """At most k readable citations, most relevant first, one per page."""
    cands = []
    for i in dict.fromkeys(ids or []):
        s = src.get(i)
        if not s:
            continue
        rel = (s.get("relevance") or {}).get("score")
        if rel is None:
            got = ledger.get(i)
            rel = book.of(got).score if got else 0
        overlap = len(terms(text) & terms(s.get("title", "") + " " + s.get("snippet", ""))) if text else 0
        cands.append((overlap, rel, i, s))
    cands.sort(key=lambda c: (-c[0], -c[1]))
    out, seen = [], set()
    for _, _, i, s in cands:
        url = s.get("url", "").split("#p")[0]
        if url not in seen:
            seen.add(url)
            out.append({"id": i, "url": url, "label": domain(url) or i})
        if len(out) >= k:
            break
    return out


def _price(raw) -> str:
    price = re.sub(r"^(yes|no)[.,]\s*", "", str(raw or ""), flags=re.I).strip()
    if not re.search(r"\d|free", price, re.I) or is_question(price):
        return "not stated in sources"
    if not re.search(r"\d", price) and re.search(r"free", price, re.I):
        return "free basic use" + ("; paid plan (price not stated)" if re.search(
            r"pro|premium|paid|plan|subscription", price, re.I) else "")
    return short(price, 90)


def competitor_rows(d: dict, ledger, book, frame) -> List[dict]:
    """Counted competitors (direct, substitute, adjacent), re-classified on the saved evidence, plus a row for
    forums and groups when the evidence shows people asking for this there."""
    out = (d.get("agents", {}).get("competitor") or {}).get("output") or {}
    src = {s["id"]: s for s in d.get("sources", [])}
    all_ids = [s.id for s in ledger.all()]
    rows = []
    for c in out.get("competitors") or []:
        if not isinstance(c, dict) or not c.get("name"):
            continue
        c2 = identity.classify(dict(c), c["name"], ledger, book, all_ids)
        pricing = str(c.get("pricing") or "")
        ids = list(c2.get("identity_source_ids") or [])
        own = [i for i in ids if c2.get("official_domain") and
               domain(src.get(i, {}).get("url", "")) == c2.get("official_domain")]
        rows.append({"name": c["name"], "relation": c2.get("relation"), "verified": c2.get("verified") is True,
                     "official_domain": c2.get("official_domain") or "", "price_short": _price(pricing),
                     "free": bool(FREE_RX.search("%s %s" % (_price(pricing), pricing))),
                     "monthly": economics.prices_in(pricing), "non_app": False,
                     "cites": _cite(own or ids, c["name"] + " " + str(c2.get("description", "")), src, ledger, book)})
    forum_ids = [s["id"] for s in d.get("sources", []) if any(h in s.get("url", "") for h in FORUM_HOSTS)
                 and (s.get("relevance") or {}).get("label") in ("relevant", "weak")
                 and frame.need & terms(s.get("title", "") + " " + s.get("snippet", ""))]
    if forum_ids:
        rows.append({"name": "Online forums and community groups", "relation": "substitute", "verified": True,
                     "official_domain": "", "price_short": "free", "free": True, "monthly": [], "non_app": True,
                     "cites": _cite(forum_ids, "", src, ledger, book)})
    for r in rows:
        r["source"] = (r["cites"] or [{}])[0].get("id", "")
    counted = [r for r in rows if r["verified"] and r["relation"] in identity.COUNTED]
    return sorted(counted, key=lambda r: ORDER.get(r["relation"], 3))


def checked_claims(d: dict, rows: List[dict], frame) -> List[dict]:
    """Saved claim records, re-screened with current rules and re-validated (downgrade only)."""
    src = {s["id"]: s for s in d.get("sources", [])}
    vendors = validators.vendor_domains(rows)
    out = []
    for c in d.get("claims", []):
        c2 = claimlib.rescreen(c, frame)
        res = validators.assess_claim(c2, src, vendors)
        c2["validation"], c2["status"] = res, res["status_after"]
        out.append(c2)
    return out


def prices_from_findings(questions: Dict[str, dict], comps: List[dict]) -> List[dict]:
    """Competitor prices stated in validated Q-R1 findings (a vendor's own page is the right source for its price),
    attributed to the competitor named in the finding. Marks competitors whose finding says they are free."""
    out = []
    for f in (questions.get("Q-R1") or {}).get("findings") or []:
        if f.get("role") != "finding" or f.get("status") not in synthesis.USABLE:
            continue
        text = f.get("text", "")
        for c in comps:
            if c.get("relation") not in ("direct", "substitute"):
                continue  # an adjacent product's price is not this product's price anchor
            first = c["name"].split()[0] if c["name"].split() else ""
            if not first or len(first) < 4 or not re.search(r"\b%s" % re.escape(first), text, re.I):
                continue
            if re.search(r"\bfree\b", text, re.I) and not economics.prices_in(text):
                c["free"] = True
                c["price_short"] = c["price_short"] if c["price_short"] not in ("", "not stated in sources") else \
                    "free (%s)" % f["id"]
            vals = economics.prices_in(text)
            if vals:
                out.append({"name": c["name"], "monthly": vals, "source": (f.get("source_ids") or [""])[0]})
                if c["price_short"] in ("", "not stated in sources"):
                    c["price_short"] = "$%s/month (%s)" % ("/".join("%g" % v for v in vals), f["id"])
    return out


def _to_num(tok: str) -> float:
    t = tok.lower().replace(",", "").strip()
    mult = 1000 if t.endswith(("k", "thousand")) else 1e6 if t.endswith("million") else 1
    t = re.sub(r"\s?(k|thousand|million)$", "", t)
    try:
        return float(t) * mult
    except ValueError:
        return 0.0


def market_count(questions: Dict[str, dict], brief) -> Optional[dict]:
    """A local count of people/businesses from validated, local Q-M1 findings (None if there is none)."""
    q = questions.get("Q-M1") or {}
    for f in q.get("findings") or []:
        if f.get("role") != "finding" or f.get("status") not in synthesis.USABLE:
            continue
        text = f.get("text", "") + " " + f.get("passage", "")
        if brief.geography and not (terms(brief.geography) <= terms(text)):
            continue
        for m in PEOPLE_RX.finditer(text):
            v = _to_num(m.group(1))
            if v >= 50:
                return {"value": v, "unit": m.group(2).lower(), "source_id": (f.get("source_ids") or [""])[0],
                        "text": f.get("text", "")[:200], "finding": f["id"]}
    return None


def wtp_findings(questions: Dict[str, dict]) -> List[dict]:
    q = questions.get("Q-W1") or {}
    # a finding AGAINST paying ("would not pay more than $10") is a ceiling, not evidence that customers will pay
    return [f for f in q.get("findings") or [] if f.get("role") == "finding" and f.get("status") in synthesis.USABLE
            and f.get("stance") != "contradicts" and economics.prices_in(f.get("text", ""))]


def saved_questions(d: dict, brief, comps: List[dict], extract_fn: Optional[Callable] = None) -> Dict[str, dict]:
    """Answer each research question from the saved sources only (no web)."""
    frame = ResearchFrame.from_plan(d.get("plan", {}), d.get("idea", ""))
    book = RelevanceBook(frame)
    ledger = ledger_from_sources(d.get("sources", []))
    vendors = validators.vendor_domains(comps)
    products = [c["name"] for c in comps if not c.get("non_app")]
    names = [c["name"] for c in comps if c.get("verified") and c.get("relation") in ("direct", "substitute")
             and not c.get("non_app")]
    analyst = Analyst(ledger, None, book, brief, None, lambda *a, **k: None, extract_fn)
    out = {}
    used: set = set()  # one passage answers one question; no repetition across sections
    sources = ledger.all()
    for q in catalog(brief, names):
        query = " ".join([q.text, " ".join(q.keywords)] + [t for _, t in q.queries + q.disconfirm])
        ids = [s.id for s in rank(query, sources, lambda s: s.text + " " + s.url, 30)]
        pk = packet(q, ids, ledger, book, vendors)
        res = {"id": q.id, "topic": q.topic, "question": q.text, "extract": q.extract, "hypotheses": q.hypotheses,
               "queries": [{"query": "(saved evidence only; no new searches)", "origin": "saved"}],
               "candidate_ids": ids, "packet": [s.id for s in pk], "attempt": 1, "repair_reason": ""}
        if extract_fn is None:
            from .analyst import extractive
            res.update(extractive(q, pk, frozenset(frame.core | frame.need), used))
        else:
            res.update(analyst._ask(q, pk, None))
        res.update(analyst.validate(q, res, vendors, products))
        out[q.id] = res
    return out


def build(d: dict, regenerated: bool = False, illustrative: bool = False,
          extract_fn: Optional[Callable] = None) -> dict:
    v4 = d.get("v4") or {}
    brief = IdeaBrief.from_dict(v4["brief"]) if v4.get("brief") else build_brief(d.get("idea", ""), {}, d.get("plan"))
    frame = ResearchFrame.from_plan(d.get("plan", {}), d.get("idea", ""))
    ledger = ledger_from_sources(d.get("sources", []))
    comps = competitor_rows(d, ledger, RelevanceBook(frame), frame)
    mode = "live" if v4.get("questions") else ("saved_model" if extract_fn else "saved_extractive")
    questions = v4.get("questions") or saved_questions(d, brief, comps, extract_fn)
    stated = prices_from_findings(questions, comps)
    free = [c["name"] for c in comps if c["verified"] and c["relation"] in ("direct", "substitute") and c["free"]]
    econ = v4.get("economics") or economics.build(
        brief, wtp_findings(questions),
        [c for c in comps if c["verified"] and c["relation"] in ("direct", "substitute") and c["monthly"]]
        + stated,
        market_count(questions, brief), free, illustrative or bool(v4.get("illustrative_projection")))
    syn = synthesis.synthesize(brief, questions, comps, econ)
    for h in brief.hypotheses:
        h.evidence = syn["hypotheses"].get(h.id, {}).get("level", "none")
    srcs = {s["id"]: s for s in d.get("sources", [])}
    return {
        "schema": SCHEMA, "generated": date.today().isoformat(), "regenerated_from_saved_data": regenerated,
        "evidence_mode": mode, "title": "Startup assessment: %s" % (brief.product[:60] or "idea"),
        "idea": brief.founder_statement, "brief": brief.to_dict(), "questions": questions,
        "competition": {"rows": comps}, "economics": econ, "synthesis": syn,
        "claims": checked_claims(d, comps, frame),
        "source_run": {"created": d.get("created"), "workflow": d.get("workflow", ""),
                       "models": (d.get("run_info") or {}).get("models", {})},
        "status": {"execution": d.get("status", "complete")},
        "sources": {k: {"url": v.get("url", ""), "title": v.get("title", "")} for k, v in srcs.items()},
        "repairs": v4.get("repairs", []), "question_review": v4.get("question_review", {}),
    }


def trusted_view(model: dict) -> dict:
    """What the publication gate may take numbers from: computed economics, the brief, experiments, competitor
    prices, and only validated question findings."""
    qs = {}
    for k, q in model["questions"].items():
        qs[k] = {"findings": [{"text": f.get("text"), "passage": f.get("passage")} for f in q.get("findings") or []
                              if f.get("status") in synthesis.USABLE]}
    return {"brief": model["brief"], "economics": model["economics"], "experiments": model["synthesis"]["experiments"],
            "checks": model["synthesis"]["checks"], "competition": model["competition"]["rows"], "questions": qs,
            "claims": [c for c in model.get("claims", []) if c.get("status") in synthesis.USABLE]}
