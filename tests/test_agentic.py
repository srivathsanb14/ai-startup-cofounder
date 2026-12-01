"""Tests for the agentic layer: decision-driven planning, two-judge verification, the skeptic, self-consistency,
model escalation, lessons across runs and the founder loop. No network and no model server."""
import json
from pathlib import Path

import pytest

import stubweb
from startup_cofounder import decision, founder, lessons, redteam, report, synthesis, verify
from startup_cofounder.analyst import consensus
from startup_cofounder.brief import build_brief
from startup_cofounder.claims import CONTROL_PASSAGE
from startup_cofounder.config import Config
from startup_cofounder.pipeline import Pipeline
from startup_cofounder.questions import catalog

FIX = Path(__file__).parent / "fixtures"
CLIMB = ("A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, "
         "availability, experience, and climbing discipline")


def _q(qid, hyps, findings):
    return {"id": qid, "hypotheses": hyps, "status": "answered", "findings": findings}


def _f(fid, stance="supports", status="supported", text="Climbers say finding partners is hard", passage=""):
    return {"id": fid, "role": "finding", "status": status, "stance": stance, "text": text,
            "passage": passage or text, "source_ids": ["E1"], "validation": {"independent_domains": 1}}


# ------------------------------------------------------------------ decision planner
def test_pivotality_targets_the_assumptions_the_verdict_depends_on():
    b = build_brief(CLIMB, None)
    piv = decision.pivotality(b, decision.snapshot(b, {}, []))
    assert set(piv) <= set(decision.DECISIVE)
    assert piv["H-D1"] > 0 and piv["H-V1"] > 0  # problem and payment can each change the verdict
    assert all(0 <= v <= 1 for v in piv.values())


def test_resolved_assumptions_lose_decision_value_and_order_follows_it():
    b = build_brief(CLIMB, None)
    qs = catalog(b, [])
    empty = decision.pivotality(b, decision.snapshot(b, {}, []))
    first = decision.next_question(b, qs, empty)
    assert any(empty.get(h, 0) == max(empty.values()) for h in first.hypotheses)
    results = {"Q-C1": _q("Q-C1", ["H-D1"], [_f("Q-C1-F1")]), "Q-C2": _q("Q-C2", ["H-D1", "H-D2"], [_f("Q-C2-F1")])}
    later = decision.pivotality(b, decision.snapshot(b, results, []))
    assert later["H-D1"] < empty["H-D1"]  # answered: worth less than before


def test_question_scores_rank_feasibility_below_payment():
    b = build_brief(CLIMB, None)
    qs = {q.id: q for q in catalog(b, [])}
    piv = decision.pivotality(b, decision.snapshot(b, {}, []))
    s = decision.question_scores(b, list(qs.values()), piv)
    assert s["Q-W1"] > s["Q-F1"]


# ------------------------------------------------------------------ self-consistency
def test_consensus_keeps_majority_findings_only():
    a = {"statement": "Climbers use Reddit threads to find partners", "source_ids": ["E1"]}
    b = {"statement": "People pay $20 a month for partner apps", "source_ids": ["E2"]}
    runs = [{"status": "answered", "findings": [a, b]},
            {"status": "answered", "findings": [dict(a, statement="Climbers find partners in Reddit threads")]},
            {"status": "partial", "findings": [a]}]
    out = consensus(runs)
    assert [f["source_ids"] for f in out["findings"]] == [["E1"]]
    assert out["low_agreement"][0]["source_ids"] == ["E2"] and out["consistency"]["samples"] == 3
    assert out["status"] == "answered"


# ------------------------------------------------------------------ two-judge verification
def _judge(passage, hypothesis, control_ok=True):
    def fn(system, user, schema):
        import re
        ids = re.findall(r"ITEM (\S+)", user)
        items = [{"id": i, "passage": ("no" if control_ok else "yes") if i.endswith("-K") else passage,
                  "hypothesis": hypothesis} for i in ids]
        return {"items": items}, None
    return fn


def test_judges_demote_a_reading_the_passage_does_not_support():
    b = build_brief(CLIMB, None)
    results = {"Q-C1": _q("Q-C1", ["H-D1"], [_f("Q-C1-F1")])}
    out = verify.verify(results, b, [("a", _judge("no", "supports")), ("b", _judge("no", "supports"))], None,
                        4096, 1600)
    f = results["Q-C1"]["findings"][0]
    assert out["checked"] == 1 and f["status"] == "unsupported" and out["changes"]
    assert verify.requalify(results["Q-C1"]) == "insufficient"


def test_judges_neutralise_a_competitor_page_read_as_customer_proof():
    b = build_brief(CLIMB, None)
    results = {"Q-C1": _q("Q-C1", ["H-D1"], [_f("Q-C1-F1", text="Gora connects climbers with partners nearby")])}
    verify.verify(results, b, [("a", _judge("yes", "unrelated")), ("b", _judge("yes", "unrelated"))], None, 4096, 1600)
    f = results["Q-C1"]["findings"][0]
    assert f["status"] == "supported" and f["stance"] == "neutral"
    levels = synthesis.hypothesis_levels(b.hypotheses, results)
    assert levels["H-D1"]["level"] != "supported"


def test_a_judge_that_accepts_the_control_is_ignored():
    b = build_brief(CLIMB, None)
    results = {"Q-C1": _q("Q-C1", ["H-D1"], [_f("Q-C1-F1")])}
    out = verify.verify(results, b, [("rubber", _judge("no", "unrelated", control_ok=False))], None, 4096, 1600)
    assert results["Q-C1"]["findings"][0]["status"] == "supported"  # its votes do not count
    assert out["judges"][0]["control"] == "failed" and not out["judges"][0]["reliable"]
    rows, cid = verify.prompt_items(verify.decisive_findings(results, b), None)
    assert any(r["passage"] == CONTROL_PASSAGE for r in rows) and cid.endswith("-K")


def test_only_decisive_findings_are_sent_to_the_judges():
    b = build_brief(CLIMB, None)
    results = {"Q-C1": _q("Q-C1", ["H-D1"], [_f("A", stance="neutral"), _f("B", status="unsupported"), _f("C")])}
    assert [f["id"] for _, f, _ in verify.decisive_findings(results, b)] == ["C"]


# ------------------------------------------------------------------ skeptic
def test_skeptic_question_looks_for_evidence_against():
    b = build_brief(CLIMB, None)
    sq = redteam.skeptic_question(b, "H-V1", catalog(b, []))
    assert sq.id == "S-V1" and sq.hypotheses == ["H-V1"] and "NOT true" in sq.text
    assert sq.queries and any("pay" in q for _, q in sq.queries)


# ------------------------------------------------------------------ lessons
def test_lessons_promote_good_queries_and_skip_empty_ones(tmp_path):
    results = {"Q-C2": {"findings": [{"role": "finding", "status": "supported"}], "queries": [
        {"tool": "web_search", "query": "climbing partner reddit", "results": 8, "relevant": 6},
        {"tool": "web_search", "query": "climbing partner app review", "results": 5, "relevant": 0}]}}
    rec = lessons.learn(results, [], "climbing partner app", "Pittsburgh")
    path = tmp_path / "lessons.json"
    lessons.save(path, rec)
    got = lessons.recall(path, "climbing partner finder")
    assert len(got) == 1 and lessons.recall(path, "restaurant supplier marketplace") == []
    b = build_brief(CLIMB, None)
    qs = catalog(b, [])
    q = next(x for x in qs if x.id == "Q-C2")
    q.queries = [("web_search", "climbing partner app review"), ("web_search", "other query")]
    log = lessons.apply(qs, got)
    assert q.queries[0] == ("web_search", "climbing partner reddit")
    assert ("web_search", "climbing partner app review") not in q.queries and log["dropped"] >= 1


# ------------------------------------------------------------------ founder loop
def test_clarifying_questions_ask_only_about_gaps():
    qs = founder.clarifying_questions("A social app that helps climbers find climbing partners at the gym")
    fields = [q["field"] for q in qs]
    assert "launch" in fields and "payer" in fields and len(qs) <= 3
    done = founder.clarifying_questions(CLIMB + ". Climbers pay a $5 monthly subscription.")
    assert "launch" not in [q["field"] for q in done] and "payer" not in [q["field"] for q in done]
    assert founder.with_answers("An app.", {"launch": "Pittsburgh"}) == "An app. Launch: Pittsburgh."


def test_experiment_results_feed_back_into_the_verdict():
    d = json.loads((FIX / "run_20261106.json").read_text())
    m = report.build(d, regenerated=True)
    d["v4"] = {"brief": m["brief"], "questions": m["questions"]}
    d["report"] = m
    before = m["synthesis"]["hypotheses"]["H-V1"]["level"]
    founder.apply_results(d, {"H-V1": {"outcome": "fail", "note": "0 of 12 climbers paid $5"}})
    after = report.build(d)
    assert after["synthesis"]["hypotheses"]["H-V1"]["level"] == "contradicted" != before
    assert d["founder_results"][0]["outcome"] == "fail"
    assert founder.parse('H-D3=pass:"34 climbers a week"') == ("H-D3", {"outcome": "pass", "note": "34 climbers a week"})
    with pytest.raises(ValueError):
        founder.parse("nonsense")


# ------------------------------------------------------------------ willingness to pay
def test_a_refusal_to_pay_is_not_price_evidence():
    q = {"Q-W1": {"findings": [{"role": "finding", "status": "supported", "stance": "contradicts",
                                "text": "cafes would not pay more than $10 a month"}]}}
    assert report.wtp_findings(q) == []


# ------------------------------------------------------------------ whole pipeline
@pytest.fixture(scope="module")
def agentic_run(tmp_path_factory):
    with pytest.MonkeyPatch.context() as mp:
        stubweb.install(mp, [])
        tmp = tmp_path_factory.mktemp("agentic")
        cfg = Config(backend="mock", max_workers=1, cache_dir=tmp / "c", output_dir=tmp / "o", resume=False,
                     second_judge_model="judge-2", escalate_model="bigger")
        return Pipeline(cfg, llm=stubweb.ScriptedSmallModel()).run(stubweb.IDEA, fresh=True).to_dict()


def test_pipeline_records_every_agentic_decision(agentic_run):
    ag = agentic_run["v4"]["agentic"]
    steps = [e for e in ag["decisions"] if e["asked"] not in (None, "final")]
    assert len(steps) >= 9 and all("pivotality" in e for e in ag["decisions"])
    assert ag["skeptic"] and all(s in agentic_run["v4"]["questions"] for s in ag["skeptic"])
    assert len(ag["verification"].get("judges", [])) in (0, 2)
    assert ag["settings"]["second_judge_model"] == "judge-2"
    roles = {t["role"] for t in agentic_run["trace"] if t.get("type") == "llm_call"}
    assert {"analyst", "skeptic"} <= roles


def test_skeptic_findings_count_towards_their_hypothesis(agentic_run):
    brief = agentic_run["v4"]["brief"]
    for sid in agentic_run["v4"]["agentic"]["skeptic"]:
        hid = agentic_run["v4"]["questions"][sid]["hypotheses"][0]
        assert sid in next(h for h in brief["hypotheses"] if h["id"] == hid)["questions"]
