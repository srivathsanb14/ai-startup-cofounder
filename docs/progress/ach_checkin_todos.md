# Ach check-in follow-ups (Nov 2026)

Checklist extracted from the presentation / check-in notes. Items marked **done in code** landed in this repo
pass; items marked **lab window** need GPU time (Thu evening → Wed morning).

## What Ach asked for

| # | Ask | Status | Where |
|---|---|---|---|
| 1 | **# of tokens** this requires | **done in code** | `llm.py` cumulative `prompt_tokens_est` / `reply_tokens_est` (+ API usage when the server returns it); `metrics.summarize`; appendix §J |
| 2 | **Time to run the model** | **done in code** | `run_info.elapsed_s`, per-client `seconds`, `metrics.llm_seconds` / `llm_share_of_wall`; `scripts/bench_models.py` for isolated call timing |
| 3 | **Splits for different businesses** | **done in code (v1)** | `archetypes.py` → `IdeaBrief.archetype`; archetype-specific questions in `questions.py`; economics caveats in `economics2.py` |
| 4 | **Other financial sources** (Glassdoor, Crunchbase, …) | **done in code** | Q-O1 + retrieval financial templates; `validators.COMPANY_DATA` / `company_data` source type |
| 5 | **How we use LangGraph / LangChain** | **documented** | We do **not**. Custom Python orchestrator in `pipeline.py`. See [ARCHITECTURE.md](../ARCHITECTURE.md#langchain--langgraph) |
| 6 | **GPU runtime / model choice** (Grok, Qwen 14B, …) | **lab window** | Measure with `scripts/bench_models.py` and a full run; record in the table below |
| 7 | **Architecture: 1 LLM vs many + orchestrator** | **documented + recorded in runs** | Dual optional clients (`LLM_MODEL` + `LLM_FAST_MODEL`); many roles, one orchestrator. See architecture section below |

## Likely missed / also useful from the check-in

These were not in the pen notes but match how Ach usually pushes on agent projects:

- [ ] Controlled **3B vs 7B vs 14B** comparison on the **same** idea + frozen search cache (progress doc already flags this)
- [ ] Report a single **cost/latency scorecard** per demo (tokens × time × model) — metrics block is in JSON; make a slide
- [ ] Clarify **what is free vs paywalled** on Glassdoor/Crunchbase (scraped SERP snippets only; no authenticated API yet)
- [ ] Marketplace / hardware **economics templates** beyond caveats (still subscription-shaped arithmetic)
- [ ] Whether Ach wants a **LangGraph migration** for teaching alignment, or is fine with the custom graph (our answer: custom is intentional)

## Lab GPU window (Thu 4 PM → Wed morning)

Use this block when booking the lab:

```bash
# 1) Isolated prompt timing / VRAM (Ollama or OpenAI-compatible)
.venv/bin/python scripts/bench_models.py --models qwen2.5:7b-instruct qwen2.5:14b-instruct

# 2) Full assessment (record run_info.metrics from outputs/*.json)
LLM_MODEL=qwen2.5:14b-instruct LLM_TIMEOUT=900 RUN_MINUTES=90 \
  .venv/bin/python -m startup_cofounder "YOUR IDEA HERE" --fresh
```

| Model | Host / GPU | Wall s | LLM s | Prompt tok est | Reply tok est | Notes |
|---|---|---|---|---|---|---|
| qwen2.5:7b-instruct | | | | | | |
| qwen2.5:14b-instruct | | | | | | |
| (other / Grok if available) | | | | | | |

## Architecture answer (for Ach)

1. **Orchestrator:** plain Python (`Pipeline` in `pipeline.py`), not LangChain/LangGraph. Stages are explicit functions with checkpoints.
2. **LLM instances:** one OpenAI-compatible client by default; optional **fast** client for extraction when `LLM_FAST_MODEL` is set. Roles are prompts + JSON schemas, not separate processes.
3. **Tools:** code owns search/fetch; the model only proposes structured actions/answers.
4. **Why not LangGraph:** fewer dependencies on lab machines, full control of budgets/checkpoints/schema fallbacks, and the course already grades agent *design* more than framework choice. A LangGraph port remains possible later if teaching alignment requires it.

## Remaining chip-away order

1. Fill the GPU timing table (lab window).
2. Slide: tokens + wall time + model for the demo idea.
3. If Ach wants deeper business splits: marketplace take-rate model and hardware BOM path in `economics2.py`.
4. Optional: authenticated Crunchbase/Glassdoor APIs (out of scope until keys exist).
