"""The founder in the loop: clarify before research, and feed experiment results back into the verdict.

Before: code reads the founder's sentence (no model) and asks at most three questions about gaps that change what the
research looks for: where to launch, who pays, how it makes money, who exactly the first customer is. The answers are
appended to the idea in the founder's own words, so the brief's fidelity check treats them as founder statements.

After: the memo ends in experiments with pass lines. When the founder has run one, they record the outcome
(pass / fail and what they saw). Each result becomes founder evidence on that experiment's hypothesis: first-hand,
independent of any vendor, and labelled as founder-reported. The verdict, key findings and next experiments are then
recomputed by the same deterministic code, so the founder sees exactly what changed and why.

    python -m startup_cofounder.update outputs/<idea>.json H-D3=pass:"34 climbers a week, 55% matched"
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

from .brief import build_brief

GENERIC_CUSTOMER = re.compile(r"^(users?|people|customers?|everyone|target customers|consumers|businesses)$", re.I)
LOCAL_HINT = re.compile(r"\b(local|nearby|near me|neighbou?rhood|in-person|meet|partners?|venue|gym|cafe|restaurant|"
                        r"shop|club|campus|city)\b", re.I)


def clarifying_questions(idea: str, limit: int = 3) -> List[dict]:
    """Gaps in the founder's sentence that would change the research, most consequential first (code only)."""
    b = build_brief(idea, None)
    qs = []
    if not b.geography and (b.network_product or LOCAL_HINT.search(idea)):
        qs.append({"field": "launch", "question": "Where will you launch first (a city, campus or region)?",
                   "why": "local market counts and whether enough users meet at the same place depend on it"})
    if b.payer in ("", "unknown") or not re.search(r"\b(pay|subscri|fee|commission|ads?|sponsor|free)\b", idea, re.I):
        qs.append({"field": "payer", "question": "Who pays, and how: the users (subscription, per use) or a business "
                                                 "(venues, employers, advertisers)?",
                   "why": "willingness-to-pay research and the break-even both depend on the payer"})
    if GENERIC_CUSTOMER.match(b.target_customer.strip()):
        qs.append({"field": "customer", "question": "Who exactly is your first customer?",
                   "why": "every search is aimed at that group's own discussions"})
    return qs[:limit]


def with_answers(idea: str, answers: Dict[str, str]) -> str:
    labels = {"launch": "Launch", "payer": "Payment", "customer": "First customers"}
    said = ["%s: %s." % (labels.get(k, k.title()), v.strip().rstrip(".")) for k, v in answers.items() if v and v.strip()]
    return idea.strip() + (" " + " ".join(said) if said else "")


def apply_results(d: dict, results: Dict[str, dict]) -> dict:
    """results: {hypothesis_id: {"outcome": "pass"|"fail", "note": str}}. Mutates and returns d."""
    v4 = d.setdefault("v4", {})
    qs = v4.setdefault("questions", {})
    brief = v4.get("brief") or {}
    exps = {e.get("hypothesis_id"): e for e in ((d.get("report") or {}).get("synthesis") or {}).get("experiments", [])}
    log = d.setdefault("founder_results", [])
    for hid, r in results.items():
        outcome = str(r.get("outcome", "")).lower()
        if outcome not in ("pass", "fail"):
            continue
        e = exps.get(hid, {})
        qid = "F-" + hid[2:]
        note = (r.get("note") or "").strip() or ("met" if outcome == "pass" else "missed") + " its pass line"
        finding = {"id": qid + "-F1", "section": "founder", "field": qid, "kind": "fact", "role": "finding",
                   "text": "Founder experiment (%s): %s" % (outcome, note), "status": "supported",
                   "stance": "supports" if outcome == "pass" else "contradicts", "source_ids": [],
                   "passage": note, "claim_type": "founder_reported",
                   "validation": {"independent_domains": 1, "source_types": ["founder_experiment"],
                                  "status_after": "supported"}}
        qs[qid] = {"id": qid, "topic": "founder", "question": "Founder experiment: %s" % (e.get("method") or hid),
                   "hypotheses": [hid], "status": "answered", "findings": [finding], "queries": [], "packet": [],
                   "answer": finding["text"], "unknown": "", "mode": "founder", "attempt": 1,
                   "independent_findings": 1, "contradicting": int(outcome == "fail"),
                   "threshold": e.get("threshold", "")}
        for h in brief.get("hypotheses", []):
            if h.get("id") == hid and qid not in h.get("questions", []):
                h.setdefault("questions", []).append(qid)
        log.append({"date": time.strftime("%Y-%m-%d"), "hypothesis": hid, "outcome": outcome, "note": note})
    return d


def parse(arg: str) -> tuple:
    m = re.match(r"(H-[A-Z]\d+)=(pass|fail)(?::(.*))?$", arg.strip(), re.I)
    if not m:
        raise ValueError("expected H-XN=pass|fail[:note], got %r" % arg)
    return m.group(1).upper(), {"outcome": m.group(2).lower(), "note": (m.group(3) or "").strip().strip('"')}


def update(path: Path, results: Dict[str, dict]) -> dict:
    from .render import model_for, render
    d = json.loads(Path(path).read_text())
    before = ((d.get("report") or {}).get("synthesis") or {}).get("verdict", {}).get("verdict")
    apply_results(d, results)
    model = model_for(d)
    d["report"], d["report_schema"] = model, model["schema"]
    memo, appendix = render(model, d)
    path = Path(path)
    path.write_text(json.dumps(d, indent=2, default=str))
    path.with_suffix(".md").write_text(memo)
    path.with_name(path.stem + "-appendix.md").write_text(appendix)
    return {"verdict_before": before, "verdict_after": model["synthesis"]["verdict"]["verdict"],
            "reason": model["synthesis"]["verdict"]["reason"], "memo": str(path.with_suffix(".md"))}


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(argv if argv is not None else sys.argv[1:])
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    results = dict(parse(a) for a in argv[1:])
    out = update(Path(argv[0]), results)
    print("verdict: %s -> %s\nreason: %s\nmemo: %s" % (out["verdict_before"], out["verdict_after"], out["reason"],
                                                         out["memo"]))
    return 0
