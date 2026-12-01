from __future__ import annotations

import json
import re
import time
from typing import Dict, List, Optional

import requests

from .config import Config
from .tokens import estimate, reply_tokens

Messages = List[Dict[str, str]]


class LLMError(RuntimeError):
    pass


class OpenAICompatLLM:
    """Chat client for any OpenAI-compatible endpoint (Ollama, vLLM, llama.cpp, LM Studio).

    With `schema`, requests schema-constrained decoding (`response_format: json_schema`). Servers that do not
    support it are detected by an HTTP 400 and we degrade to plain JSON mode, then to unconstrained output.
    """

    def __init__(self, config: Config, model: Optional[str] = None) -> None:
        self.config = config
        self.model = model or config.model
        self.budget = None
        # Token fields: *_est are character-based (~3.2 chars/token); *_api come from the server when present.
        self.stats = {
            "calls": 0, "incomplete": 0, "errors": 0, "over_context": 0, "seconds": 0.0,
            "max_prompt_tokens_est": 0, "prompt_tokens_est": 0, "reply_tokens_est": 0,
            "prompt_tokens_api": 0, "completion_tokens_api": 0, "by_role": {},
        }

    def _bump_role(self, role: str, seconds: float, prompt_est: int, reply_est: int) -> None:
        key = role or "unknown"
        row = self.stats["by_role"].setdefault(key, {"calls": 0, "seconds": 0.0,
                                                     "prompt_tokens_est": 0, "reply_tokens_est": 0})
        row["calls"] += 1
        row["seconds"] = round(row["seconds"] + seconds, 3)
        row["prompt_tokens_est"] += prompt_est
        row["reply_tokens_est"] += reply_est

    def chat(self, messages: Messages, temperature: Optional[float] = None, json_mode: bool = False,
             schema: Optional[dict] = None) -> str:
        cfg = self.config
        first = messages[0]["content"] if messages else ""
        role_m = re.match(r"ROLE: (\w+)", first)
        role = role_m.group(1) if role_m else ""
        reply = reply_tokens(role, cfg.max_tokens, cfg.context_tokens, cfg.coordinator_tokens)
        prompt_est = sum(estimate(m.get("content", "")) for m in messages)
        self.stats["calls"] += 1
        self.stats["max_prompt_tokens_est"] = max(self.stats["max_prompt_tokens_est"], prompt_est)
        self.stats["prompt_tokens_est"] += prompt_est
        if prompt_est + reply > cfg.context_tokens:
            self.stats["over_context"] += 1  # callers fit prompts; this records any that still overflow
        started = time.monotonic()
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": cfg.temperature if temperature is None else temperature,
            "stream": False,
            # Bound generation per role so prompt + reply fit the context window (LLM_MAX_TOKENS stays the ceiling).
            "max_tokens": reply,
        }
        formats = []
        if schema:
            formats.append({"type": "json_schema", "json_schema": {"name": "output", "schema": schema}})
        if json_mode or schema:
            formats.append({"type": "json_object"})
        formats.append(None)  # last resort: no constraint
        headers = {"Authorization": "Bearer " + cfg.api_key}
        url = cfg.base_url + "/chat/completions"
        last_err = None
        attempt = 0
        while attempt < cfg.llm_attempts:
            if self.budget and not self.budget.available():
                raise LLMError("Time budget reached; skipping this call.")
            fmt = formats[0]
            if fmt:
                payload["response_format"] = fmt
            else:
                payload.pop("response_format", None)
            try:
                timeout = min(cfg.timeout, self.budget.remaining()) if self.budget else cfg.timeout
                resp = requests.post(url, json=payload, headers=headers, timeout=max(0.1, timeout))
                if resp.status_code == 400 and len(formats) > 1:
                    formats.pop(0)  # server rejected this format; try the next one without using up a retry
                    continue
                if resp.status_code >= 500:
                    raise LLMError("server error %d: %s" % (resp.status_code, resp.text[:200]))
                resp.raise_for_status()
                body = resp.json()
                choice = body["choices"][0]
                content = choice["message"]["content"] or ""
                elapsed = time.monotonic() - started
                self.stats["seconds"] += elapsed
                reply_est = estimate(content) if content else 0
                self.stats["reply_tokens_est"] += reply_est
                usage = body.get("usage") or {}
                if usage:
                    self.stats["prompt_tokens_api"] += int(usage.get("prompt_tokens") or 0)
                    self.stats["completion_tokens_api"] += int(usage.get("completion_tokens") or 0)
                self._bump_role(role, elapsed, prompt_est, reply_est)
                if choice.get("finish_reason") == "length":
                    # Incomplete generation: the extractor retries a shorter complete answer (bounded).
                    self.stats["incomplete"] += 1
                    return ""
                return content
            except (requests.RequestException, LLMError, KeyError, ValueError) as exc:
                last_err = exc
                attempt += 1
                if attempt < cfg.llm_attempts:
                    delay = min(1.5 * attempt, self.budget.remaining()) if self.budget else 1.5 * attempt
                    time.sleep(delay)
        self.stats["errors"] += 1
        raise LLMError(
            "LLM call failed (%s). Is your model server running at %s?" % (last_err, cfg.base_url)
        )


class MockLLM:
    """Deterministic stand-in so the whole pipeline can be demoed and tested without a model.

    Output is generic scaffolding, clearly labelled, never real research. It answers the pipeline's extraction
    prompts and quotes the first retrieved headline so grounding checks pass honestly.
    """

    def chat(self, messages: Messages, temperature: Optional[float] = None, json_mode: bool = False,
             schema: Optional[dict] = None) -> str:
        system = messages[0]["content"]
        role = re.search(r"ROLE: (\w+)", system).group(1)
        first_user = messages[1]["content"]
        idea_match = re.search(r"IDEA: (.+)", first_user)
        idea = idea_match.group(1).strip() if idea_match else "the idea"

        if role == "coordinator":
            return json.dumps(self._plan(idea))
        if role == "brief":  # restates the founder's sentence without adding anything
            from .brief import fallback_fields
            said = re.search(r"FOUNDER'S IDEA: (.+)", first_user)
            fb = fallback_fields(said.group(1) if said else idea)
            return json.dumps(dict(fb, geography="", stage="idea", payer="unknown", business_model="", constraints=[],
                                   exclusions=[], riskiest_assumption=""))
        if role == "qcritic":
            return json.dumps({"verdicts": [{"id": q, "verdict": "yes", "reason": "[mock]"}
                                            for q in re.findall(r"^(Q-[A-Z]\d+) \|", first_user, re.M)]})
        if role == "qplanner":  # the mock keeps the catalogue (the merge logic is tested with scripted replies)
            return json.dumps({"questions": []})
        if role == "judge":  # passage check by word overlap; stance from the claimed direction words (conservative)
            items = []
            for iid, finding, passage, hyp in re.findall(
                    r"ITEM (\S+)\n  FINDING: (.+)\n  PASSAGE: (.+)\n  HYPOTHESIS: (.+)", first_user):
                words = set(re.findall(r"[a-z]{4,}", finding.lower()))
                hit = len(words & set(re.findall(r"[a-z]{4,}", passage.lower())))
                against = re.search(r"works fine|would not|won't|went back|no need|don't need|stopped", finding, re.I)
                items.append({"id": iid, "passage": "yes" if words and hit >= 0.6 * len(words) else "no",
                              "hypothesis": "contradicts" if against else "supports", "reason": "[mock] overlap"})
            return json.dumps({"items": items})
        if role in ("analyst", "skeptic"):  # quotes the first evidence sentence that is not a question
            items = re.findall(r"\[(E\d+)\] (.+)\n\s+url: .+\n\s+(.+)", first_user)
            for sid, title, snippet in items:
                sent = next((s for s in re.split(r"(?<=[.!?])\s+", snippet) if len(s) > 30 and not s.strip()
                             .endswith("?")), "")
                if sent:
                    return json.dumps({"status": "partial", "answer": "[mock] " + sent[:160], "findings": [
                        {"statement": sent[:200], "type": "fact", "stance": "neutral", "source_ids": [sid]}],
                        "unknown": "[mock] not analysed"})
            return json.dumps({"status": "insufficient", "answer": "", "findings": [],
                               "unknown": "[mock] no evidence"})
        if role == "planner":  # the mock never asks for more evidence
            return json.dumps({"action": "finish", "missing": "", "reason": "[mock] evidence reviewed"})
        if role == "verifier":  # supported only when most claim words appear in the passage (conservative)
            checks = []
            for cid, claim, passage in re.findall(r"CLAIM (\S+): (.+)\n  PASSAGE \[[^\]]*\]: (.+)", first_user):
                claim = claim.split(": ", 1)[-1]  # mock findings read "Search result for <role>: <quoted text>"
                words = set(re.findall(r"[a-z]{4,}", claim.lower()))
                hit = len(words & set(re.findall(r"[a-z]{4,}", passage.lower())))
                checks.append({"id": cid, "status": "supported" if words and hit >= 0.6 * len(words) else "unsupported",
                               "reason": "[mock] word overlap check"})
            return json.dumps({"checks": checks})
        hits = re.findall(r"\[(E\d+)\] (.+)", first_user)
        cite, title = ([hits[0][0]], hits[0][1].strip()) if hits else ([], "")
        if role == "candidates":
            names = []
            for _, t in hits:
                word = re.sub(r"[^A-Za-z0-9]", "", t.split()[0]) if t.split() else ""
                if len(word) >= 4 and word not in names:
                    names.append(word)
            names = names[:4] or ["Alpha (mock)", "Beta (mock)", "Gamma (mock)"]
            return json.dumps({"candidates": [{"name": n, "what_it_is": "[mock]"} for n in names]})
        if role == "profile":
            who = re.search(r"CANDIDATE: (.+)", first_user)
            return json.dumps(self._profile(who.group(1).strip() if who else "Unknown", cite, title, hits, first_user))
        return json.dumps(self._final(role, idea, cite, title))

    @staticmethod
    def _plan(idea: str) -> dict:
        head = re.split(r"\b(?:for|that|to|which|in)\b", idea)[0]
        words = [w for w in re.findall(r"[A-Za-z-]+", head) if w.lower() not in ("a", "an", "the")]
        return {
            "idea_summary": "[mock] " + idea,
            "category": " ".join(words[-3:]).lower() or "[mock] category",
            "payer": "consumer",
            "problem": idea,
            "industry": "unspecified",
            "search_keywords": idea.split()[:4],
            "tasks": {"competitor": "Find the top three existing players."},
        }

    @staticmethod
    def _profile(name: str, cite: List[str], title: str, hits=(), first_user: str = "") -> dict:
        own = [(i, t) for i, t in hits if name.lower() in t.lower()]
        if own:
            cite, title = [own[0][0]], own[0][1].strip()
        snippet = ""
        if cite:  # describe the product from its own evidence item (title + snippet), never invent
            m = re.search(r"\[%s\] .+\n\s+url: .*\n\s+(.+)" % re.escape(cite[0]), first_user)
            snippet = m.group(1).strip()[:160] if m else ""
        finding = ([{"claim": "Search result for %s: %s" % (name, title), "kind": "fact", "source_ids": cite}]
                   if cite else [{"claim": "[mock] placeholder for %s" % name, "kind": "estimate", "source_ids": []}])
        return {"name": name, "url": "", "description": "[mock] %s" % (snippet or title or "placeholder"),
                "relation": "direct",
                "intended_customer": "[mock] same customers", "pricing": "unknown",
                "strengths": ["brand"], "weaknesses": ["generic"], "source_ids": cite, "findings": finding}

    @staticmethod
    def _final(role: str, idea: str, cite: List[str], title: str = "") -> dict:
        if role == "competitor_summary":
            return {"summary": "[mock] competitor summary for %s" % idea, "differentiation": "[mock] hypothesis",
                    "differentiation_status": "hypothesis", "switch_reasons": ["[mock] reason"],
                    "unknowns": ["[mock] pricing of alternatives"], "white_space": ""}
        raise ValueError("mock model has no reply for role %r" % role)


def build_llm(config: Config, fast: bool = False):
    """The main model, or (fast=True) the cheaper model for extraction. They are the same unless LLM_FAST_MODEL is set."""
    if config.backend == "mock":
        return MockLLM()
    return OpenAICompatLLM(config, model=(config.fast_model or config.model) if fast else config.model)
