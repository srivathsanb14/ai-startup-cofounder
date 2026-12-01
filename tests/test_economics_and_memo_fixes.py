"""Regression tests for economics input hygiene and memo rendering.

Covers: one-time app prices are not read as monthly subscriptions, adjacent products do not set the price anchor,
a large break-even volume in a single launch area is flagged, the verdict reason is never empty, the 30-day plan
only references experiments that exist, saved runs record their workflow, the planner cannot add exclusions the
founder did not state, and willingness to pay needs a price in the cited source.
"""
from startup_cofounder import economics, report, synthesis
from startup_cofounder.brief import build_brief

CLIMB = ("A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, "
         "availability, experience, and climbing discipline")


def test_one_time_prices_are_not_monthly():
    assert economics.prices_in("LogSent costs $2.99 once") == []
    assert economics.prices_in("Unlock everything for $4.99 lifetime") == []
    assert economics.prices_in("$3.99 one-time purchase") == []
    assert economics.prices_in("$9.99 to unlock the full version") == []
    # unchanged behaviour for real subscription prices and unlabelled prices
    assert economics.prices_in("$59.99/year or $7.99 per month") == [5.0, 7.99]
    assert economics.prices_in("Pro costs $6") == [6.0]


def test_adjacent_products_do_not_set_the_price():
    comps = [
        {"name": "Gora", "relation": "direct", "verified": True, "free": False, "price_short": "", "monthly": []},
        {"name": "Lattice Training", "relation": "adjacent", "verified": True, "free": False, "price_short": "",
         "monthly": []},
    ]
    questions = {"Q-R1": {"findings": [
        {"id": "F1", "role": "finding", "status": "supported", "text": "Lattice Training plans cost $20 per month",
         "source_ids": ["E1"]},
        {"id": "F2", "role": "finding", "status": "supported", "text": "Gora Premium costs $5 per month",
         "source_ids": ["E2"]},
    ]}}
    stated = report.prices_from_findings(questions, comps)
    assert [s["name"] for s in stated] == ["Gora"]


def test_large_local_breakeven_is_flagged():
    b = build_brief(CLIMB, {}, {})
    assert b.geography
    e = economics.build(b, comp_prices=[{"name": "Cheap", "monthly": [0.5], "source": "E1"}])
    need = e["scenarios"][e["base_scenario"]]["breakeven_active"]
    assert need is None or need > economics.LOCAL_BREAKEVEN_WARN
    if need:
        assert any("single launch area" in c for c in e["checks"])
    # a sensible price does not trigger the warning
    e2 = economics.build(b)
    assert not any("single launch area" in c for c in e2["checks"])


def test_verdict_reason_is_never_empty():
    b = build_brief(CLIMB, {}, {})
    levels = {h: {"level": "supported", "contradicting": 0} for h in ("H-D1", "H-D2", "H-D3", "H-V1")}
    econ = {"unit": {"contribution_per_paying_month": 5.0}, "market_check": None}
    v = synthesis.verdict(b, levels, [], econ)
    assert v["verdict"] == "validate_first"
    assert "()" not in v["reason"] and v["reason"].strip()


def test_thirty_day_plan_matches_experiment_count():
    import copy
    import json
    from pathlib import Path
    from startup_cofounder import memo
    d = json.loads((Path(__file__).parent / "fixtures" / "run_20261106.json").read_text())
    m = report.build(d, regenerated=True)
    for n in (0, 1, 2, 3):
        mm = copy.deepcopy(m)
        exps = mm["synthesis"]["experiments"]
        mm["synthesis"]["experiments"] = (exps * 3)[:n]
        plan = [l for l in memo.render_memo(mm).splitlines() if l.startswith("**Next 30 days:**")][0]
        for k in range(n + 1, 5):
            assert "Experiment %d" % k not in plan


def test_saved_run_records_questions_workflow():
    from startup_cofounder.pipeline import Assessment, WORKFLOW_VERSION
    a = Assessment(idea="x", created="2026-11-30", plan={}, results={}, sources=[], v4={"brief": {}})
    assert WORKFLOW_VERSION == "questions-v2" and a._raw_dict()["workflow"] == WORKFLOW_VERSION


def test_planner_cannot_invent_exclusions():
    b = build_brief(CLIMB, {"exclusions": ["outdoor climbers", "beginners"]}, {})
    assert b.exclusions == []
    assert any("exclusion 'outdoor climbers'" in f for f in b.fidelity_flags)
    founder = "A scheduling app for independent coffee shops in Austin. It is not a payroll system."
    b2 = build_brief(founder, {"exclusions": ["payroll system", "restaurants"]}, {})
    assert "payroll system" in b2.exclusions and "restaurants" not in b2.exclusions


def test_willingness_to_pay_needs_money_in_the_source():
    """'Climbers in Pittsburgh are willing to pay', citing a post about outdoor partners, is not in the source."""
    from startup_cofounder.analyst import Analyst
    from startup_cofounder.evidence import EvidenceLedger
    from startup_cofounder.questions import catalog
    from startup_cofounder.relevance import RelevanceBook, ResearchFrame
    plan = {"category": "indoor climbing social apps"}
    ledger = EvidenceLedger()
    ledger.add("web_search", [{"title": "Looking for climbing partners", "url": "https://www.reddit.com/r/pittsburgh/x",
                               "snippet": "26 (M) looking to find climbing partners around Pittsburgh for outdoor "
                                          "climbing this spring. Anyone around?"},
                              {"title": "Would you pay for a partner app?", "url": "https://www.reddit.com/r/climbing/y",
                               "snippet": "Honestly I would pay $3 a month for an app that finds climbing partners "
                                          "at my gym in Pittsburgh."}])
    b = build_brief(CLIMB, {}, plan)
    an = Analyst(ledger, None, RelevanceBook(ResearchFrame.from_plan(plan, CLIMB)), b, None, lambda *a, **k: None)
    q = next(q for q in catalog(b, []) if q.id == "Q-W1")
    res = {"findings": [
        {"statement": "Climbers in Pittsburgh are willing to pay for finding climbing partners.", "type": "fact",
         "stance": "supports", "source_ids": ["E1"]},
        {"statement": "A Pittsburgh climber would pay $3 a month for an app that finds climbing partners at the gym.",
         "type": "fact", "stance": "supports", "source_ids": ["E2"]}],
        "status": "answered", "packet": ["E1", "E2"], "mode": "model"}
    out = an.validate(q, res, {}, [])
    roles = [f["role"] for f in out["findings"]]
    assert roles[0] == "not_in_source"
    assert roles[1] != "not_in_source"
