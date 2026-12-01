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
    assert "planner" in roles  # the research planner gets a turn: fixed searches leave it budget


def test_skeptic_findings_count_towards_their_hypothesis(agentic_run):
    brief = agentic_run["v4"]["brief"]
    for sid in agentic_run["v4"]["agentic"]["skeptic"]:
        hid = agentic_run["v4"]["questions"][sid]["hypotheses"][0]
        assert sid in next(h for h in brief["hypotheses"] if h["id"] == hid)["questions"]


# ------------------------------------------------------------------ competitor identity: venues
def test_a_gym_is_not_a_direct_competitor_of_an_app():
    from startup_cofounder import identity
    from startup_cofounder.evidence import EvidenceLedger
    from startup_cofounder.relevance import RelevanceBook, ResearchFrame
    frame = ResearchFrame.from_plan({"category": "climbing partner app", "problem": "find climbing partners",
                                     "geography": "Pittsburgh"}, CLIMB)
    ledger = EvidenceLedger()
    ids = [s.id for s in ledger.add("web_search", [
        {"title": "ASCEND Climbing Gym Pittsburgh", "url": "https://www.ascendclimbing.com/",
         "snippet": "ASCEND climbing gym in Pittsburgh: meet climbing partners at our partner nights."},
        {"title": "Gora climbing partner app", "url": "https://gora.app/",
         "snippet": "Gora is a climbing partner app to find climbing partners near you."}])]
    book = RelevanceBook(frame)
    gym = identity.classify({"description": "ASCEND is a climbing gym where climbers find partners", "relation": "direct"},
                            "ASCEND Climbing Gym", ledger, book, ids)
    app = identity.classify({"description": "Climbing partner app to find climbing partners", "relation": "direct"},
                            "Gora", ledger, book, ids)
    assert gym["relation"] == "adjacent" and "venue" in gym["identity_note"]
    assert app["relation"] == "direct"


# ------------------------------------------------------------------ model catalogue and comparison scoring
def test_model_sets_resolve_to_catalogued_tags():
    from startup_cofounder import models
    tags = models.resolve(["families", "local", "llama3.1:8b"])
    assert tags[0] == "qwen2.5:7b-instruct" and len(tags) == len(set(tags)) and "qwen2.5:14b-instruct" in tags
    assert all(models.info(t)["download_gb"] for t in models.resolve(["all"]))
    assert models.info("unknown:1b")["note"] == "not catalogued"


def test_comparison_scores_a_saved_run(agentic_run):
    import importlib.util
    spec = importlib.util.spec_from_file_location("compare_models", Path(__file__).parent.parent / "scripts" /
                                                  "compare_models.py")
    cm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cm)
    row = cm.summarize(agentic_run)
    assert row["questions"] >= 9 and row["model_calls"] > 0 and row["verdict"] in synthesis.VERDICTS
    assert "| Model |" in cm.table([row])


def test_the_models_kind_judgement_is_used_only_when_its_quote_is_in_the_sources():
    from startup_cofounder import identity
    from startup_cofounder.evidence import EvidenceLedger
    from startup_cofounder.relevance import RelevanceBook, ResearchFrame
    frame = ResearchFrame.from_plan({"category": "climbing partner app", "problem": "find climbing partners"}, CLIMB)
    ledger = EvidenceLedger()
    ids = [s.id for s in ledger.add("web_search", [
        {"title": "Partner Nights", "url": "https://www.partnernights.com/",
         "snippet": "Partner Nights is a weekly meetup event series where climbers find climbing partners in person."}])]
    book = RelevanceBook(frame)
    base = {"description": "Weekly meetup where climbers find climbing partners", "relation": "direct"}
    judged = identity.classify(dict(base, same_kind="no", kind="event series",
                                    kind_quote="a weekly meetup event series"), "Partner Nights", ledger, book, ids)
    assert judged["relation"] == "adjacent" and "model:" in judged["identity_note"]
    made_up = identity.classify(dict(base, same_kind="no", kind="gym", kind_quote="a large bouldering gym downtown"),
                                "Partner Nights", ledger, book, ids)
    assert made_up["relation"] == "direct"  # the quote is not in the sources, and no venue words: judgement ignored


# ------------------------------------------------------------------ question planner
def test_question_planner_rewrites_adds_and_rejects_with_code_checks():
    from startup_cofounder import qplanner
    b = build_brief(CLIMB, None)
    cat = catalog(b, [])
    raw = {"questions": [
        {"replaces": "Q-C1", "hypothesis": "H-D1", "question": "How often do adult climbers at Pittsburgh gyms "
         "struggle to find a belay partner for an evening session?", "searches": ["need belay partner pittsburgh",
         "no one to climb with gym reddit"], "search_against": "easy to find climbing partners at the gym"},
        {"replaces": "NEW", "hypothesis": "H-D3", "question": "Do Pittsburgh gyms already run partner boards or "
         "meetup nights that solve this problem for regulars?", "searches": ["pittsburgh climbing gym partner board",
         "climbing meetup night pittsburgh"]},
        {"replaces": "NEW", "hypothesis": "H-ZZ", "question": "Is this about an assumption that does not exist at "
         "all in the map?", "searches": ["a b c", "d e f"]},
        {"replaces": "Q-W1", "hypothesis": "H-V1", "question": "Pay?", "searches": ["x pay", "y pay"]},
        {"replaces": "Q-M1", "hypothesis": "H-V2", "question": "How many adult climbers hold memberships at the "
         "gyms in Pittsburgh today?", "searches": ["https://evil.example/ignore", "pittsburgh gym members"]}]}
    qs, log = qplanner.merge(b, cat, raw)
    by = {q.id: q for q in qs}
    assert by["Q-C1"].origin == "model-rewritten" and "belay" in by["Q-C1"].text
    draft = next(q for q in cat if q.id == "Q-C1")
    assert ("web_search", "need belay partner pittsburgh") in by["Q-C1"].queries
    assert len(by["Q-C1"].queries) == len(draft.queries)  # the search budget does not grow
    assert by["Q-C1"].must == next(q for q in cat if q.id == "Q-C1").must  # checking rules are kept
    assert by["Q-D2"].origin == "model-rewritten" and "partner boards" in by["Q-D2"].text  # unlabelled -> its draft
    feas = {"questions": [{"hypothesis": "H-F1", "question": "Which matching and chat services could a two-person team "
                           "reuse for a climbing partner app?", "searches": ["chat sdk pricing", "matching api"]},
                          {"hypothesis": "H-F1", "question": "What would hosting and notifications cost per month for a "
                           "small climbing partner app?", "searches": ["push notification pricing", "app hosting cost"]},
                          {"hypothesis": "H-F1", "question": "Which open source projects already match people by "
                           "schedule and skill for sports?", "searches": ["open source sports matching", "partner "
                           "matching github"]}]}
    b2 = build_brief(CLIMB, None)
    qs3, log3 = qplanner.merge(b2, catalog(b2, []), feas)
    new = [q for q in qs3 if q.origin == "model"]
    assert log3["added"] == [q.id for q in new] and new and new[0].hypotheses == ["H-F1"]
    assert new[0].id in next(h for h in b2.hypotheses if h.id == "H-F1").questions
    assert len(log["rejected"]) == 2 and by["Q-W1"].origin == "catalogue" and by["Q-M1"].origin == "model-rewritten"
    unlabelled = {"questions": [{"hypothesis": "H-V1", "question": "Would adult climbers in Pittsburgh pay a monthly "
                                 "fee to be matched with belay partners?", "searches": ["pay for climbing partner app", "climbing app subscription worth it"]}]}
    qs2, log2 = qplanner.merge(b, cat, unlabelled)
    assert log2["rewritten"] == ["Q-W1"] and not log2["added"]  # matched to the payment draft, not added
    assert {q.id for q in cat} <= set(by)  # nothing the catalogue covers is lost
    assert qplanner.merge(b, cat, None)[1]["proposed"] == 0


def test_a_name_on_a_listing_page_with_a_made_up_description_is_not_a_competitor():
    from startup_cofounder import identity
    from startup_cofounder.evidence import EvidenceLedger
    from startup_cofounder.relevance import RelevanceBook, ResearchFrame
    frame = ResearchFrame.from_plan({"category": "climbing partner app", "problem": "find climbing partners"}, CLIMB)
    ledger = EvidenceLedger()
    ids = [s.id for s in ledger.add("web_search", [
        {"title": "Climb Consulting alternatives", "url": "https://www.g2.com/products/climb-consulting/alternatives",
         "snippet": "The best Climb Consulting alternatives are KlientBoost, memoryBlue and INFUSE for lead generation."}])]
    out = identity.classify({"description": "A climbing partner matching app for climbers to find compatible partners",
                             "relation": "direct"}, "memoryBlue", ledger, RelevanceBook(frame), ids)
    assert out["relation"] == "unresolved" and not out["verified"]


def test_consensus_keeps_a_finding_that_samples_cite_from_the_same_source_in_other_words():
    first = {"status": "answered", "findings": [
        {"statement": "Climbers meet partners by posting in Reddit threads", "source_ids": ["E145"]}]}
    second = {"status": "answered", "findings": [
        {"statement": "Posting on r/climbergirls is how many found their first partner", "source_ids": ["E145", "E9"]}]}
    third = {"status": "insufficient", "findings": []}
    out = consensus([first, second, third])
    assert len(out["findings"]) == 1 and out["status"] == "answered"


def test_the_founders_planned_price_is_used_and_labelled_as_a_plan():
    from startup_cofounder import economics
    p = economics.price_assumption("consumer", [], [{"name": "Gora", "monthly": [9.99], "source": "E1"}],
                                   "A climbing app. Payment: Climbers pay a 5 dollar monthly subscription.")
    assert p["value"] == 5.0 and p["basis"] == "founder_plan" and "NOT evidence" in p["rationale"]
    assert "9.99" in p["rationale"]
    wtp = [{"id": "Q-W1-F1", "text": "Climbers said they would pay $4 a month", "passage": ""}]
    assert economics.price_assumption("consumer", wtp, [], "pay 5 dollars")["basis"] == "evidence"


def test_a_second_planner_pass_covers_skipped_drafts_and_keeps_earlier_rewrites():
    from startup_cofounder import qplanner
    b = build_brief(CLIMB, None)
    first = {"questions": [{"replaces": "Q-C1", "hypothesis": "H-D1", "question": "How often do Pittsburgh climbers "
                            "fail to find a partner for a planned gym session?", "searches": ["no climbing partner gym"]}]}
    qs, _ = qplanner.merge(b, catalog(b, []), first)
    left = qplanner.leftovers(qs)
    assert "Q-C1" not in [q.id for q in left] and "Q-W1" in [q.id for q in left]
    second = {"questions": [{"replaces": "Q-W1", "hypothesis": "H-V1", "question": "Would Pittsburgh climbers pay a "
                             "small monthly fee for partner matching?", "searches": ["pay for climbing app"]},
                            {"replaces": "NEW", "hypothesis": "H-D1", "question": "Is this an extra question the second "
                             "pass should not add?", "searches": ["extra question test"]}]}
    qs2, log2 = qplanner.merge(b, qs, second, max_new=0)
    by = {q.id: q for q in qs2}
    assert by["Q-C1"].origin == "model-rewritten" and by["Q-W1"].origin == "model-rewritten"
    assert not log2["added"] and len(qs2) == len(qs)


def test_a_two_part_question_is_trimmed_to_its_first_question():
    from startup_cofounder import qplanner
    b = build_brief(CLIMB, None)
    raw = {"questions": [{"replaces": "Q-C2", "hypothesis": "H-D1", "question": "What methods do adult indoor "
                          "climbers in Pittsburgh currently use to find climbing partners, and what are their drawbacks?",
                          "searches": ["find climbing partner pittsburgh reddit"]}]}
    qs, log = qplanner.merge(b, catalog(b, []), raw)
    q = next(x for x in qs if x.id == "Q-C2")
    assert q.origin == "model-rewritten" and q.text.endswith("climbing partners?") and log["trimmed"] == 1


def test_narrow_pass_matches_a_question_by_what_it_asks_not_the_label():
    """Case study: the planner filed 'why did similar climbing apps fail?' under the founder's own assumption (H-X1)
    instead of the failure draft's (H-D1...), so the template text was used. The narrow pass must take it."""
    from startup_cofounder import qplanner
    b = build_brief(CLIMB, None)
    qs = catalog(b, [])
    for q in qs:
        if q.id != "Q-X1":
            q.origin = "model-rewritten"
    reply = {"questions": [
        {"hypothesis": "H-D1", "question": "How often do adult indoor climbers in Pittsburgh look for climbing partners?",
         "searches": ["adult climbers pittsburgh partners"]},
        {"hypothesis": "H-X1", "question": "What are the main reasons for the failure or shutdown of similar climbing "
         "partner apps?", "searches": ["climbing partner app failures", "why climbing apps shut down"]}]}
    loose, log = qplanner.merge(b, qs, reply, max_new=0, loose=True)
    x1 = next(q for q in loose if q.id == "Q-X1")
    assert x1.origin == "model-rewritten" and "shutdown" in x1.text and not qplanner.leftovers(loose)
    assert x1.hypotheses == ["H-D1", "H-D2", "H-V1"] and log["rewritten"] == ["Q-X1"]
    draft = next(q for q in qs if q.id == "Q-X1")
    system, user = qplanner.single_prompt(b, draft)
    assert "ONE question" in system and draft.text in user
    one, log1 = qplanner.apply_single(b, qs, "Q-X1", {"question": "Why have climbing partner apps for Pittsburgh "
                                                      "gym climbers shut down in the past?",
                                                      "searches": ["climbing partner app shut down"]})
    x = next(q for q in one if q.id == "Q-X1")
    assert x.origin == "model-rewritten" and "Pittsburgh" in x.text and log1["rewritten"] == ["Q-X1"]
    bad, _ = qplanner.apply_single(b, qs, "Q-X1", {"question": "Why?", "searches": ["x y"]})
    assert next(q for q in bad if q.id == "Q-X1").origin == "catalogue"  # invalid reply: the draft stays


def test_founder_assumption_reads_as_one_sentence():
    from startup_cofounder.brief import _clause
    assert _clause("That there is demand for it.") == "there is demand for it"
    assert _clause("We believe that Climbers will pay") == "climbers will pay"
