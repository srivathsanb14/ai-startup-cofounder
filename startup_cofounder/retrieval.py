"""Deterministic retrieval: query templates -> parallel searches -> full-page fetch -> relevance-ranked evidence packs.

No LLM is involved here, so this stage is fast, repeatable and cacheable. The model's job starts afterwards,
reading the evidence that was gathered.
"""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .evidence import EvidenceLedger
from .passages import PassageIndex, bm25
from .tools import ALL_TOOLS, get_tools
from .tools.search import page_text

# (tool, template) seed searches for the competitor agent. {category} comes from the coordinator.
COMPETITOR_QUERIES: List[Tuple[str, str]] = [
    ("web_search", "alternatives to {category}"), ("web_search", "best {category} companies"),
    ("web_search", "top {category} startups competitors"), ("news_search", "{category} competitors"),
    ("wikipedia", "{category}")]
# Second-pass seeds when an earlier pass found too little.
COMPETITOR_FOLLOWUP: List[Tuple[str, str]] = [
    ("web_search", "{category} competitors comparison"), ("web_search", "{category} vs"),
    ("news_search", "top {category} companies funding"), ("web_search", "site:crunchbase.com {category} competitors")]


@dataclass(frozen=True)
class Query:
    section: str
    tool: str
    text: str


def fill(template: str, category: str, problem: str) -> str:
    return " ".join(template.replace("{category}", category).replace("{problem}", problem).split())


def build_queries(category: str, problem: str, followup: bool = False) -> List[Query]:
    """Seed searches for the competitor agent (follow-up templates on a second pass)."""
    table = COMPETITOR_FOLLOWUP if followup else COMPETITOR_QUERIES
    return [Query("competitor", tool, fill(t, category, problem)) for tool, t in table]


def run_queries(queries: Sequence[Query], ledger: EvidenceLedger, workers: int = 8,
                on_event: Optional[Callable[[dict], None]] = None) -> Dict[str, List[str]]:
    """Run searches in parallel; returns section -> evidence ids. Disabled/blocked tools fall back to news search."""
    enabled = get_tools(list(ALL_TOOLS))
    seen = set()
    jobs = []
    for q in queries:
        tool = q.tool if q.tool in enabled else ("news_search" if "news_search" in enabled else None)
        key = (q.section, tool, q.text)
        if tool and key not in seen:
            seen.add(key)
            jobs.append((q.section, tool, q.text))

    def one(job):
        section, tool, text = job
        result = enabled[tool].run(query=text)
        if result.error and not result.sources and tool == "web_search" and "news_search" in enabled:
            result = enabled["news_search"].run(query=text)  # blocked/failed web search -> headlines instead
            tool = "news_search"
        sources = ledger.add(tool, result.sources)
        if on_event:
            on_event({"stage": "retrieval", "status": "search", "detail": "%s: %s (%d)" % (tool, text[:60], len(sources))})
        return section, [s.id for s in sources]

    out: Dict[str, List[str]] = {}
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for section, ids in pool.map(one, jobs):
            bucket = out.setdefault(section, [])
            bucket += [i for i in ids if i not in bucket]
    return out


def _fetchable(url: str) -> bool:
    return url.startswith("http") and "news.google.com" not in url and not url.lower().endswith((".pdf", ".zip"))

def fetch_url(url: str, index: PassageIndex) -> bool:
    """Download one page and index its passages. Callers validate the URL first (research.validate_action)."""
    if not _fetchable(url) or url in index.docs:
        return False
    try:
        title, text = page_text(url)
        return bool(text and index.add(url, title, text))
    except Exception:
        return False


def _dupe_key(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))[:160]


def select_evidence(question: str, ids: Sequence[str], ledger: EvidenceLedger, index: PassageIndex, book=None,
                    n_snippets: int = 10, n_passages: int = 8) -> Tuple[List, List[dict]]:
    """Relevance-gated, de-duplicated evidence for `question`, best first.

    With a RelevanceBook, irrelevant sources are excluded outright (never used to fill slots) and the BM25 order is
    weighted by relevance. Returns (sources, selection log entries).
    """
    snippets = [s for s in (ledger.get(i) for i in ids) if s is not None]
    log: List[dict] = []
    if book is not None:
        kept = []
        for s in snippets:
            rel = book.of(s)
            if rel.label == "irrelevant":
                log.append({"id": s.id, "decision": "excluded", "why": "irrelevant to research frame"})
            else:
                kept.append(s)
        snippets = kept
    scores = bm25(question, [s.text for s in snippets])
    weight = (lambda s: 0.5 + book.of(s).score) if book is not None else (lambda s: 1.0)
    order = sorted(range(len(snippets)), key=lambda i: -(scores[i] * weight(snippets[i])))
    top_snippets = [snippets[i] for i in order if scores[i] > 0 or book is None][:n_snippets]
    urls = []
    for s in snippets:
        base = s.url.split("#p")[0]
        if base and base not in urls:
            urls.append(base)
    passages = index.passages(urls)
    p_scores = bm25(question, [p[3] for p in passages])
    p_order = sorted(range(len(passages)), key=lambda i: -p_scores[i])
    chosen = list(top_snippets)
    for i in p_order[: n_passages * 2]:
        if len([c for c in chosen if c.tool == "passage"]) >= n_passages:
            break
        url, title, j, text = passages[i]
        if p_scores[i] <= 0 and book is not None:
            continue
        src = ledger.add("passage", [{"title": "%s (excerpt)" % title, "url": "%s#p%d" % (url, j), "snippet": text}])[0]
        if book is not None and book.of(src).label == "irrelevant":
            log.append({"id": src.id, "decision": "excluded", "why": "passage irrelevant to research frame"})
            continue
        chosen.append(src)
    out, seen = [], set()
    for s in chosen:
        key = _dupe_key(s.snippet or s.title)
        if s.id in {o.id for o in out}:
            continue
        if key in seen:
            log.append({"id": s.id, "decision": "excluded", "why": "duplicate passage"})
            continue
        seen.add(key)
        out.append(s)
        entry = {"id": s.id, "decision": "selected"}
        if book is not None:
            entry["relevance"] = book.of(s).to_dict()
        log.append(entry)
    return out, log


def format_source(s, chars: int = 650) -> str:
    from .relevance import neutralize
    return "[%s] %s\n    url: %s\n    %s" % (s.id, neutralize(s.title), s.url, neutralize(s.snippet[:chars]))
