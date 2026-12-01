"""Lessons that carry over between runs (a small, inspectable episodic memory).

After each run, code writes what it learned about *searching* for this kind of idea: which question queries found
relevant evidence that ended in a usable finding, which found nothing relevant, and which websites were scored
off-topic. The next run on an idea that shares category terms reads those lessons first: good queries are tried
first, empty ones are skipped, and repairs prefer what worked. Nothing a model wrote is stored, so a lesson can only
change *where* the system looks, never what a source is taken to say.

Stored as JSON (default `.cache/lessons.json`), capped, newest first.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from .relevance import terms

MAX_RECORDS = 50


def _load(path: Optional[Path]) -> List[dict]:
    if path is None or not Path(path).exists():
        return []
    try:
        data = json.loads(Path(path).read_text())
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def learn(results: Dict[str, dict], sources: Sequence[dict], category: str, geography: str) -> dict:
    """One lesson record from a finished run."""
    good: Dict[str, List[list]] = {}
    bad: Dict[str, List[list]] = {}
    for qid, q in results.items():
        usable = any(f.get("role") == "finding" and f.get("status") in ("supported", "partially_supported")
                     for f in q.get("findings") or [])
        for e in q.get("queries") or []:
            if "results" not in e or not e.get("query") or e.get("origin") == "saved":
                continue
            pair = [e.get("tool", "web_search"), e["query"]]
            if e.get("relevant", 0) == 0:
                bad.setdefault(qid, []).append(pair)
            elif usable and e.get("relevant", 0) >= 2:
                good.setdefault(qid, []).append(pair)
    off = {}
    for s in sources:
        if (s.get("relevance") or {}).get("label") == "irrelevant" and s.get("url", "").startswith("http"):
            host = s["url"].split("/")[2]
            off[host] = off.get(host, 0) + 1
    return {"created": time.strftime("%Y-%m-%d"), "category": category, "terms": sorted(terms(category)),
            "geography": geography, "good": good, "bad": bad,
            "off_topic_hosts": [h for h, n in sorted(off.items(), key=lambda x: -x[1]) if n >= 2][:10]}


def save(path: Optional[Path], record: dict) -> None:
    if path is None:
        return
    records = [r for r in _load(path) if not (r.get("category") == record["category"]
                                              and r.get("geography") == record["geography"])]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps([record] + records[:MAX_RECORDS - 1], indent=1))


def recall(path: Optional[Path], category: str, min_overlap: int = 2) -> List[dict]:
    want = terms(category)
    need = min(min_overlap, len(want)) or 1
    return [r for r in _load(path) if len(want & set(r.get("terms", []))) >= need]


def apply(questions: Sequence, lessons: Sequence[dict]) -> dict:
    """Reorder each question's queries: proven queries first, empty ones dropped (only if something remains)."""
    good: Dict[str, List[tuple]] = {}
    bad: Dict[str, set] = {}
    for r in lessons:
        for qid, pairs in (r.get("good") or {}).items():
            good.setdefault(qid, []).extend(tuple(p) for p in pairs)
        for qid, pairs in (r.get("bad") or {}).items():
            bad.setdefault(qid, set()).update(tuple(p) for p in pairs)
    log = {"records": len(lessons), "promoted": 0, "dropped": 0}
    for q in questions:
        proven = [p for p in dict.fromkeys(good.get(q.id, [])) if p not in bad.get(q.id, set())]
        kept = [p for p in q.queries if tuple(p) not in bad.get(q.id, set())]
        log["dropped"] += len(q.queries) - len(kept)
        new = [p for p in proven if p not in kept][:2]
        log["promoted"] += len(new)
        q.queries = (new + (kept or list(q.queries)))[:max(1, len(q.queries))]  # same search budget per question
        if bad.get(q.id):
            q.fallback = [p for p in q.fallback if tuple(p) not in bad[q.id]] or q.fallback
    return log
