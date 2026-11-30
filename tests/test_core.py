import pytest

from startup_cofounder.evidence import EvidenceLedger, normalize_findings
from startup_cofounder.jsonutil import extract_json


def test_extract_json_handles_noise():
    reply = '<think>hmm {not json}</think>Sure!\n```json\n{"final": {"a": "x}y"}}\n```'
    assert extract_json(reply) == {"final": {"a": "x}y"}}
    assert extract_json('prefix {"a": 1} suffix') == {"a": 1}
    with pytest.raises(ValueError):
        extract_json("no json here")


def test_ledger_dedupes_and_validates():
    ledger = EvidenceLedger()
    a = ledger.add("web_search", [{"title": "A", "url": "http://a", "snippet": "s"}])
    b = ledger.add("news_search", [{"title": "A again", "url": "http://a", "snippet": "s"}])
    assert a[0].id == b[0].id == "E1"
    assert ledger.valid_ids(["e1", "[E1]", "E9", "junk"]) == ["E1"]


def test_unsourced_facts_are_downgraded():
    ledger = EvidenceLedger()
    ledger.add("web_search", [{"title": "Meal kit market report", "url": "http://a",
                               "snippet": "The meal kit delivery market reached 12.5 billion dollars in 2024, growing 8%."}])
    findings = normalize_findings([
        {"claim": "Meal kit delivery market reached 12.5 billion in 2024", "kind": "fact", "source_ids": ["E1"]},
        {"claim": "Meal kit delivery market reached 99 billion in 2024", "kind": "fact", "source_ids": ["E1"]},
        {"claim": "Gardening robots are popular among teenagers", "kind": "fact", "source_ids": ["E1"]},
        {"claim": "no citation at all", "kind": "fact", "source_ids": ["E7"]},
        {"claim": "a guess", "kind": "estimate"},
        "bare string",
    ], ledger)
    assert (findings[0].kind, findings[0].downgraded) == ("fact", False)
    assert findings[1].kind == "estimate" and "99" in findings[1].note       # number not in source
    assert findings[2].kind == "estimate" and "wording" in findings[2].note  # unrelated claim
    assert findings[3].kind == "estimate" and findings[3].note == "no valid citation"
    assert findings[4].kind == "estimate" and not findings[4].downgraded
    assert findings[5].kind == "estimate"


def test_web_search_provider_order(monkeypatch):
    import json as _json
    from startup_cofounder.tools import search
    from startup_cofounder.tools.base import Http

    calls = []

    def fake_get(url, params=None, timeout=12, headers=None):
        calls.append((url, headers))
        if "brave" in url:
            return _json.dumps({"web": {"results": [{"title": "B", "url": "http://b", "description": "<b>d</b>"}]}})
        if "searx" in url:
            return _json.dumps({"results": [{"title": "S", "url": "http://s", "content": "c"}]})
        return "<html></html>"

    monkeypatch.setattr(Http, "get", staticmethod(fake_get))
    monkeypatch.setenv("BRAVE_API_KEY", "k")
    monkeypatch.setenv("SEARXNG_URL", "http://searx.local")
    r = search.web_search("q")
    assert r.sources[0]["title"] == "B" and r.sources[0]["snippet"] == "d"
    assert calls[0][1]["X-Subscription-Token"] == "k"

    monkeypatch.delenv("BRAVE_API_KEY")
    assert search.web_search("q").sources[0]["title"] == "S"

    monkeypatch.delenv("SEARXNG_URL")
    monkeypatch.setattr(search, "_ddgs", lambda q: (_ for _ in ()).throw(ImportError("ddgs not installed")))
    assert search.web_search("q").text == "no results"  # DuckDuckGo HTML fallback


def test_ddgs_provider_is_used_cached_and_respects_offline(monkeypatch, tmp_path):
    import sys
    import types
    from startup_cofounder.tools import search
    from startup_cofounder.tools.base import Http, OfflineError

    calls = []

    class FakeDDGS:
        def __init__(self, timeout=None):
            pass

        def text(self, query, max_results=8):
            calls.append(query)
            return [{"title": "Uber alternatives", "href": "http://x/u", "body": "Lyft, Bolt and Grab compete."}]

    monkeypatch.setitem(sys.modules, "ddgs", types.SimpleNamespace(DDGS=FakeDDGS))
    monkeypatch.delenv("BRAVE_API_KEY", raising=False)
    monkeypatch.delenv("SEARXNG_URL", raising=False)
    Http.configure(tmp_path / "http", offline=False)
    try:
        first = search.web_search("uber competitors")
        assert first.sources[0]["url"] == "http://x/u" and "Lyft" in first.sources[0]["snippet"]
        search.web_search("uber competitors")
        assert calls == ["uber competitors"]  # second call served from the disk cache
        Http.configure(tmp_path / "http", offline=True)
        assert search.web_search("uber competitors").sources  # cached results still work offline
        with pytest.raises(OfflineError):
            search.web_search("never seen before")
    finally:
        Http.configure(None, offline=False)


def test_disabled_tools_are_hidden(monkeypatch):
    from startup_cofounder.tools import get_tools
    monkeypatch.setenv("DISABLED_TOOLS", "web_search, hn_search")
    assert list(get_tools(["web_search", "news_search", "hn_search", "wikipedia"])) == ["news_search", "wikipedia"]
    monkeypatch.delenv("DISABLED_TOOLS")
    assert "web_search" in get_tools(["web_search"])
