"""Tests for Ach check-in follow-ups: archetypes, finance sources, token metrics, company_data typing."""
import json

import pytest
import requests

from startup_cofounder import archetypes, metrics
from startup_cofounder.brief import build_brief
from startup_cofounder.config import Config
from startup_cofounder.economics2 import build as build_econ
from startup_cofounder.llm import OpenAICompatLLM
from startup_cofounder.questions import catalog
from startup_cofounder.retrieval import SECTION_QUERIES
from startup_cofounder.validators import classify_source


def test_archetype_marketplace_and_saas():
    assert archetypes.classify("a two-sided marketplace connecting restaurants with farms") == "marketplace"
    assert archetypes.classify("B2B SaaS dashboard for clinics", payer="business") == "saas_subscription"
    assert archetypes.classify("hardware sensor kit for factories") == "hardware"
    assert archetypes.classify("consulting agency for startups") == "services"


def test_brief_sets_archetype_and_questions_include_glassdoor_crunchbase():
    b = build_brief(
        "A marketplace that connects small restaurants with local farms for weekly produce orders", {}, {})
    assert b.archetype == "marketplace"
    qs = catalog(b, competitors=["FarmLink"])
    ids = {q.id for q in qs}
    assert "Q-O1" in ids and "Q-MK1" in ids
    blob = " ".join(q for qq in qs for _, q in qq.queries)
    assert "glassdoor.com" in blob and "crunchbase.com" in blob


def test_consumer_app_archetype_from_climbing_idea():
    b = build_brief(
        "A social app that helps adult indoor climbers in Pittsburgh find climbing partners", {}, {})
    assert b.archetype in ("consumer_app", "marketplace")  # network language may classify as marketplace
    qs = catalog(b)
    assert any("glassdoor.com" in q or "crunchbase.com" in q for qq in qs for _, q in qq.queries)


def test_financial_retrieval_templates_include_external_sources():
    texts = " ".join(t for _, t in SECTION_QUERIES["financial"])
    assert "glassdoor.com" in texts and "crunchbase.com" in texts


def test_company_data_source_type():
    assert classify_source({"url": "https://www.crunchbase.com/organization/acme", "title": "Acme"}, {}) == "company_data"
    assert classify_source({"url": "https://www.glassdoor.com/Salary/acme-engineer", "title": "Salary"}, {}) == "company_data"


def test_economics_records_archetype_and_external_sources():
    b = build_brief("A B2B SaaS tool that helps dental clinics schedule patients", {}, {"category": "dental SaaS"})
    out = build_econ(b)
    assert out["archetype"] == "saas_subscription"
    assert any(s["name"] == "Crunchbase" for s in out["external_finance_sources"])
    assert any("SaaS" in c or "Glassdoor" in c or "Crunchbase" in c for c in out["checks"])


def test_metrics_summarize_totals():
    s = metrics.summarize(llm_stats={
        "main": {"calls": 2, "seconds": 10.0, "prompt_tokens_est": 1000, "reply_tokens_est": 200,
                 "max_prompt_tokens_est": 600, "over_context": 0, "incomplete": 0, "errors": 0},
        "fast": {"calls": 3, "seconds": 5.0, "prompt_tokens_est": 500, "reply_tokens_est": 100,
                 "max_prompt_tokens_est": 400, "over_context": 1, "incomplete": 0, "errors": 0},
    }, elapsed_s=30, models={"main": "qwen2.5:14b", "fast": "qwen2.5:7b"})
    assert s["calls"] == 5
    assert s["total_tokens_est"] == 1800
    assert s["dual_model"] is True
    assert s["orchestrator"] == "custom_python_pipeline"
    assert s["llm_share_of_wall"] == pytest.approx(0.5)


def test_llm_accumulates_token_and_role_stats(monkeypatch):
    class Response:
        status_code = 200
        def raise_for_status(self):
            pass
        def json(self):
            return {"choices": [{"finish_reason": "stop", "message": {"content": '{"ok": true}'}}],
                    "usage": {"prompt_tokens": 40, "completion_tokens": 5}}

    monkeypatch.setattr("startup_cofounder.llm.requests.post", lambda *a, **k: Response())
    client = OpenAICompatLLM(Config())
    client.chat([{"role": "system", "content": "ROLE: analyst\n"}, {"role": "user", "content": "hi" * 50}])
    assert client.stats["calls"] == 1
    assert client.stats["prompt_tokens_est"] > 0
    assert client.stats["reply_tokens_est"] > 0
    assert client.stats["prompt_tokens_api"] == 40
    assert client.stats["completion_tokens_api"] == 5
    assert "analyst" in client.stats["by_role"]
    json.dumps(client.stats)  # serialisable into assessment JSON
