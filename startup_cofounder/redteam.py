"""Red-team (skeptic) questions: for the most decisive assumptions, look specifically for evidence that they are false.

The regular questions each carry one disconfirming query, but the analyst reads a packet dominated by supportive
results, and our worst errors were one-sided readings. A skeptic investigation has its own small search budget, its
own queries (failures, people managing fine without it, refusals to pay) and a mission that only accepts evidence
against the hypothesis. Its findings join the hypothesis's evidence, so a contested assumption shows up as "mixed".
"""
from __future__ import annotations

from typing import List, Sequence

from .questions import Question

ANGLES = {
    "H-D1": ["{cust} don't need an app to {job}", "{cat} no one uses", "{job} is easy already {where}"],
    "H-D2": ["{cust} happy with {alt}", "why I stopped using {cat}", "{cat} app deleted after a week"],
    "H-D3": ["{cat} empty no users {where}", "{cat} not enough people {where}", "{cat} ghost town"],
    "H-V1": ["would not pay for {cat}", "{cat} should be free", "{cust} refuse to pay subscription {cat}"],
    "H-V2": ["{cat} niche market too small", "{cust} {where} small community"],
}


def skeptic_question(brief, hyp_id: str, base: Sequence[Question]) -> Question:
    hyp = next(h for h in brief.hypotheses if h.id == hyp_id)
    linked = [q for q in base if q.id in hyp.questions]
    where = brief.geography or ""
    fill = dict(cust=brief.target_customer or "customers", job=brief.customer_job or brief.problem,
                cat=brief.category or brief.product, where=where, alt="reddit groups" if brief.network_product
                else "current tools")
    queries: List[tuple] = []
    for q in linked:
        queries += [d for d in q.disconfirm if d not in queries]
    queries += [("web_search", " ".join(t.format(**fill).split())) for t in ANGLES.get(hyp_id, [])]
    keywords = sorted({k for q in linked for k in q.keywords})
    return Question(id="S-" + hyp_id[2:], topic=(linked[0].topic if linked else "customer"),
                    text="What evidence suggests this is NOT true: %s" % hyp.statement.replace("We believe that ", ""),
                    hypotheses=[hyp_id], prefer=list(linked[0].prefer) if linked else ["forum"],
                    queries=queries[:4], extract="evidence that the assumption is false, or that people manage fine "
                    "without the product", local=False, off_category_ok=False, vendor_ok=False, keywords=keywords)
