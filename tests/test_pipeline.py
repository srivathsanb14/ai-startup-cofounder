import json

import pytest

from startup_cofounder import competitors, retrieval, schemas
from startup_cofounder.checkpoint import Checkpoint, run_key
from startup_cofounder.config import Config
from startup_cofounder.evidence import EvidenceLedger
from startup_cofounder.extract import Extractor
from startup_cofounder.llm import MockLLM, OpenAICompatLLM
from startup_cofounder.passages import bm25, chunk, rank
from startup_cofounder.pipeline import Pipeline
from startup_cofounder.render import render
from startup_cofounder.tools import ALL_TOOLS, Tool, ToolResult

IDEA = "A video calling app for remote teams"


def _config(tmp_path, **kw):
    return Config.from_env(backend="mock", cache_dir=tmp_path / "cache", **kw)


# ---------------------------------------------------------------- passages / ranking
def test_chunk_and_rank_find_the_relevant_passage():
    text = "Uber raised prices in 2024 across cities. " * 25 + "Lyft charges 15 dollars per ride on average. " * 12
    chunks = chunk(text)
    assert len(chunks) >= 3 and all(80 <= len(c) <= 700 for c in chunks)
    best = rank("lyft price per ride", chunks + ["dogs and cats and birds " * 10], lambda x: x, 1)[0]
    assert "Lyft" in best
    assert bm25("anything", []) == []


# ---------------------------------------------------------------- retrieval
def _tool(name, fn):
    return Tool(name, "stub", {"query": "string"}, fn)


def test_run_queries_falls_back_to_news_when_web_search_fails(monkeypatch):
    monkeypatch.setitem(ALL_TOOLS, "web_search", _tool("web_search", lambda query: ToolResult(text="blocked", error=True)))
    monkeypatch.setitem(ALL_TOOLS, "news_search", _tool("news_search", lambda query: ToolResult(
        sources=[{"title": "News " + query, "url": "http://n/" + query[:6], "snippet": "s"}])))
    ledger = EvidenceLedger()
    out = retrieval.run_queries([retrieval.Query("market", "web_search", "market size")], ledger)
    assert len(out["market"]) == 1 and ledger.get(out["market"][0]).tool == "news_search"


def test_disabled_search_is_replaced_by_news(monkeypatch):
    calls = []
    monkeypatch.setitem(ALL_TOOLS, "web_search", _tool("web_search", lambda query: calls.append("web") or ToolResult()))
    monkeypatch.setitem(ALL_TOOLS, "news_search", _tool("news_search", lambda query: ToolResult(
        sources=[{"title": "n", "url": "http://n/1", "snippet": "s"}])))
    monkeypatch.setenv("DISABLED_TOOLS", "web_search")
    out = retrieval.run_queries([retrieval.Query("customer", "web_search", "x")], EvidenceLedger())
    assert calls == [] and out["customer"]


def test_build_queries_fill_templates():
    texts = [q.text for q in retrieval.build_queries("meal kits", "cooking is slow")]
    assert "alternatives to meal kits" in texts and not any("{" in t for t in texts)
    follow = retrieval.build_queries("meal kits", "x", followup=True)
    assert any("comparison" in q.text for q in follow) and all(q.section == "competitor" for q in follow)


# ---------------------------------------------------------------- competitors
def test_rank_candidates_orders_by_mentions_and_drops_hallucinations():
    corpus = "lyft lyft lyft uber uber bolt google"
    raw = [{"name": "Uber"}, {"name": "Lyft"}, {"name": "Zzyzx Corp"}, {"name": "Google"}, {"name": "lyft inc"}]
    assert competitors.rank_candidates(raw, corpus) == ["Lyft", "Uber"]
    assert competitors.rank_candidates(raw, corpus, skip=["Lyft"]) == ["Uber"]
    assert competitors.rank_candidates([{"name": "Anything"}], "", allow_unseen=True) == ["Anything"]
    assert competitors.rank_candidates(None, corpus) == []


# ---------------------------------------------------------------- checkpoint / extractor / llm
def test_checkpoint_roundtrip_and_corruption(tmp_path):
    ck = Checkpoint(tmp_path, run_key("idea", "model"))
    assert ck.load() == {}
    ck.save({"done": ["plan"], "raw": {"plan": {"a": 1}}})
    assert ck.load()["raw"]["plan"] == {"a": 1}
    ck.path.write_text("{not json")
    assert ck.load() == {}
    assert run_key("a", "b") != run_key("a", "c")


class Scripted:
    def __init__(self, replies):
        self.replies, self.calls = list(replies), []

    def chat(self, messages, temperature=None, json_mode=False, schema=None):
        self.calls.append(schema)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def test_extractor_repairs_unwraps_and_reports_errors():
    ok = Extractor(Scripted(["nonsense", '{"final": {"a": 1}}']))
    assert ok.run("r", "sys", "user", schemas.CANDIDATES) == ({"a": 1}, None)
    bad = Extractor(Scripted(["x", "y", "z"]))
    assert bad.run("r", "s", "u") == (None, "model never returned valid JSON")
    down = Extractor(Scripted([RuntimeError("server down")]))
    out, err = down.run("r", "s", "u")
    assert out is None and "server down" in err


class FakeResp:
    def __init__(self, status, content="{}"):
        self.status_code, self.text = status, ""
        self._content = content

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}

    def raise_for_status(self):
        pass


def test_llm_degrades_from_json_schema_to_plain(monkeypatch):
    import startup_cofounder.llm as llm_mod
    seen = []

    def fake_post(url, json=None, headers=None, timeout=None):
        fmt = json.get("response_format")
        seen.append(fmt["type"] if fmt else None)
        return FakeResp(400) if fmt else FakeResp(200, '{"ok": true}')

    monkeypatch.setattr(llm_mod.requests, "post", fake_post)
    client = OpenAICompatLLM(Config.from_env(), model="m")
    assert client.chat([{"role": "user", "content": "hi"}], json_mode=True, schema={"type": "object"}) == '{"ok": true}'
    assert seen == ["json_schema", "json_object", None]


def test_fast_model_selection():
    from startup_cofounder.llm import build_llm
    cfg = Config.from_env(fast_model="small-model", model="big-model")
    assert build_llm(cfg).model == "big-model" and build_llm(cfg, fast=True).model == "small-model"
    assert build_llm(Config.from_env(model="big-model", fast_model=""), fast=True).model == "big-model"


# ---------------------------------------------------------------- pipeline
def _memo(result):
    data = result.to_dict()
    return render(data["report"], data)


def test_end_to_end_mock_offline(tmp_path):
    result = Pipeline(_config(tmp_path, offline=True)).run(IDEA)
    assert not any(r.error for r in result.results.values())
    assert len(result.results["competitor"].output["competitors"]) >= 3
    md, _ = _memo(result)
    for heading in ("## 1. Recommendation:", "## 3. Competitive landscape and differentiation",
                    "## 5. Product feasibility and business economics", "## 7. Validation experiments and next steps"):
        assert heading in md
    assert not any("failed" in w for w in result.warnings)
    # no web evidence offline, so nothing may be presented as a sourced fact
    assert all(f.kind == "estimate" for r in result.results.values() for f in r.findings)
    json.dumps(result.to_dict(), default=str)


@pytest.fixture
def stub_web(monkeypatch):
    titles = ["Zoomly video calls review", "Meetio pricing plans compared", "Callrix alternatives guide",
              "Talkify features for remote teams"]

    # Each stub page says what the product is (video calling): a competitor needs
    # positive evidence of being in the product category, not just a name that appears somewhere.
    def search(query):
        return ToolResult(sources=[{"title": t, "url": "http://web.test/%s" % t.split()[0].lower(),
                                    "snippet": t + ": video calling app for remote teams, from 12 dollars per month."}
                                   for t in titles])

    for name in ("web_search", "news_search", "wikipedia", "hn_search"):
        monkeypatch.setitem(ALL_TOOLS, name, _tool(name, search))
    monkeypatch.setattr(retrieval, "page_text", lambda url, limit=30000: (
        "Page", "Video calling pricing and plans for remote teams. The team plan costs 12 dollars per month. " * 12))


def test_with_evidence_cites_discovers_and_verifies(tmp_path, stub_web):
    result = Pipeline(_config(tmp_path)).run(IDEA)
    comps = result.results["competitor"].output["competitors"]
    assert len(comps) >= 3 and all(c["verified"] for c in comps[:3])
    assert any(s["url"].count("#p") for s in result.sources)  # full-page passages were used as evidence
    facts = [f for r in result.results.values() for f in r.findings if f.kind == "fact"]
    assert facts and all(f.source_ids for f in facts)


class Counting(MockLLM):
    def __init__(self):
        self.calls = []

    def chat(self, messages, temperature=None, json_mode=False, schema=None):
        self.calls.append(messages[0]["content"].split("\n", 1)[0])
        return super().chat(messages, temperature, json_mode, schema)


def test_resume_skips_finished_stages(tmp_path, stub_web):
    # sequential (as on the 8 GB Mac): with parallel sections, the shared run budget makes call counts vary
    cfg = _config(tmp_path, max_workers=1)
    first = Counting()
    a = Pipeline(cfg, llm=first).run(IDEA)
    assert len(first.calls) > 8
    second = Counting()
    b = Pipeline(cfg, llm=second).run(IDEA)
    assert second.calls == []  # everything restored from the checkpoint
    verdict = lambda r: r.to_dict()["report"]["synthesis"]["verdict"]["verdict"]  # noqa: E731
    assert verdict(b) == verdict(a) and len(b.sources) == len(a.sources)
    third = Counting()
    Pipeline(cfg, llm=third).run(IDEA, fresh=True)
    assert len(third.calls) == len(first.calls)






class SchemaSpy(MockLLM):
    def __init__(self):
        self.schemas = {}

    def chat(self, messages, temperature=None, json_mode=False, schema=None):
        self.schemas[messages[0]["content"].split("\n", 1)[0]] = schema
        return super().chat(messages, temperature, json_mode, schema)


def test_requests_schema_constrained_output(tmp_path):
    spy = SchemaSpy()
    Pipeline(_config(tmp_path, offline=True), llm=spy).run(IDEA)
    from startup_cofounder.analyst import ANALYST_SCHEMA
    from startup_cofounder.brief import BRIEF_SCHEMA
    assert spy.schemas["ROLE: coordinator"] is schemas.COORDINATOR
    assert spy.schemas["ROLE: brief"] is BRIEF_SCHEMA
    assert spy.schemas["ROLE: candidates"] is schemas.CANDIDATES
    assert spy.schemas["ROLE: analyst"] is ANALYST_SCHEMA


# ---------------------------------------------------------------- robustness and guardrails
def test_short_idea_rejected(tmp_path):
    with pytest.raises(ValueError):
        Pipeline(_config(tmp_path)).run("hi")


class BrokenLLM:
    def chat(self, messages, temperature=None, json_mode=False, schema=None):
        return "I am a chatty model that never emits JSON."


def test_pipeline_survives_garbage_model(tmp_path):
    result = Pipeline(_config(tmp_path, offline=True), llm=BrokenLLM()).run("A marketplace for used lab equipment")
    assert result.warnings
    assert "## 1. Recommendation:" in _memo(result)[0]  # must still render from the founder's words alone


def test_pipeline_populates_all_outputs(tmp_path):
    result = Pipeline(_config(tmp_path, offline=True)).run("An app that matches restaurants with local farms")
    model = result.to_dict()["report"]
    assert model["brief"]["hypotheses"] and len(model["questions"]) >= 8
    assert model["synthesis"]["experiments"] and model["economics"]["assumptions"]
    md, appendix = _memo(result)
    for heading in ("## 1. Recommendation:", "## 5. Product feasibility and business economics",
                    "## 7. Validation experiments and next steps"):
        assert heading in md
    for heading in ("## B. Assumptions map", "## C. Research questions and findings", "## D. Economics",
                    "## H. Sources", "## I. Runtime and models"):
        assert heading in appendix




class TitleThenNames(MockLLM):
    """First candidate call returns only article titles (all invalid); the retry returns real names."""

    def __init__(self):
        self.candidate_calls = 0

    def chat(self, messages, temperature=None, json_mode=False, schema=None):
        if messages[0]["content"].startswith("ROLE: candidates"):
            self.candidate_calls += 1
            names = ["Best Ride-Hailing Apps in 2026", "E16"] if self.candidate_calls == 1 else [
                "Zoomly", "Meetio", "Callrix"]
            return json.dumps({"candidates": [{"name": n} for n in names]})
        return super().chat(messages, temperature, json_mode, schema)


def test_candidate_retry_recovers_after_invalid_names(tmp_path, stub_web):
    llm = TitleThenNames()
    result = Pipeline(_config(tmp_path), llm=llm).run(IDEA)
    assert llm.candidate_calls >= 2
    assert [c["name"] for c in result.results["competitor"].output["competitors"]][:3] == ["Zoomly", "Meetio", "Callrix"]


def test_no_competitors_means_no_invented_summary(tmp_path):
    class NoNames(MockLLM):
        def chat(self, messages, temperature=None, json_mode=False, schema=None):
            if messages[0]["content"].startswith("ROLE: candidates"):
                return json.dumps({"candidates": []})
            return super().chat(messages, temperature, json_mode, schema)

    result = Pipeline(_config(tmp_path, offline=True), llm=NoNames()).run(IDEA)
    out = result.results["competitor"].output
    assert out["competitors"] == [] and "No competitors could be confirmed" in out["summary"]


def test_cli_writes_memo_appendix_and_data(tmp_path):
    from startup_cofounder.cli import main
    out = tmp_path / "sub" / "r.md"
    assert main(["--mock", "--offline", "--fresh", "--out", str(out), "An app for matching farms with chefs"]) == 0
    data = json.loads(out.with_suffix(".json").read_text())
    assert data["workflow"] == "questions-v2" and data["report_schema"] == "report-v4"
    assert out.read_text().startswith("# ") and (tmp_path / "sub" / "r-appendix.md").exists()


def test_profile_marked_not_competitor_is_dropped(tmp_path, stub_web):
    class Picky(MockLLM):
        def chat(self, messages, temperature=None, json_mode=False, schema=None):
            out = super().chat(messages, temperature, json_mode, schema)
            if messages[0]["content"].startswith("ROLE: profile") and "CANDIDATE: Meetio" in messages[1]["content"]:
                data = json.loads(out)
                data["is_competitor"] = False
                return json.dumps(data)
            return out

    result = Pipeline(_config(tmp_path), llm=Picky()).run(IDEA)
    names = [c["name"] for c in result.results["competitor"].output["competitors"]]
    assert "Meetio" not in names and names
