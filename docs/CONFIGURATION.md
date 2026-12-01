# Configuration and troubleshooting

Settings come from environment variables, optionally loaded from `.env` in the project root (copy `.env.example`).
Real environment variables override `.env`; command-line flags override both.

## Environment variables

**Model server**

| Variable | Default | Meaning |
|---|---|---|
| `LLM_BACKEND` | `openai` | `openai` = any OpenAI-compatible server; `mock` = placeholder model |
| `LLM_BASE_URL` | `http://localhost:11434/v1` | Server root (Ollama shown) |
| `LLM_MODEL` | `qwen2.5:7b-instruct` | Main model, as the server names it |
| `LLM_FAST_MODEL` | empty | Optional smaller model for the extraction calls; empty means `LLM_MODEL` |
| `LLM_API_KEY` | `ollama` | Bearer token; local servers ignore it |
| `LLM_TEMPERATURE` | `0.2` | Low is better for structured output |
| `LLM_TIMEOUT` | `600` | Seconds per model call |
| `LLM_ATTEMPTS` | `3` | Attempts per call (schema-constrained, then repair) |
| `LLM_MAX_TOKENS` | `1600` | Ceiling on any reply; per-role caps in `tokens.py` are lower |
| `COORDINATOR_MAX_TOKENS` | `800` | Ceiling for the coordinator reply |
| `LLM_CONTEXT_TOKENS` | `4096` | The server's real context window; prompts are fitted to it (it does not change the server) |

**Run budget and research limits**

| Variable | Default | Meaning |
|---|---|---|
| `RUN_MINUTES` | `0` (no limit) | Time ceiling; research stops early enough to finish the report |
| `QUESTION_REPAIRS` | `3` | Repairs of the weakest questions per run |
| `COMPETITOR_PROFILES` | `4` | Competitor candidates profiled (minimum 3) |
| `SECTION_SEARCHES`, `SECTION_FETCHES` | `5`, `2` | Searches and page reads per research step |
| `PLANNER_STEPS` | `2` | Model-proposed research actions in the competitor loop |
| `RUN_SEARCHES`, `RUN_FETCHES` | `45`, `16` | Searches and page reads per run |
| `CLAIM_CHECK` | `1` | `0` skips the model fact-checker on competitor claims |
| `MAX_WORKERS` | `4` | Parallel searches |
| `RESUME` | `1` | `0` ignores checkpoints from an interrupted run |
| `ILLUSTRATIVE_PROJECTION` | `0` | `1` shows a labelled 5-year projection even without evidence-based inputs |

**Agentic layer** (see DESIGN.md, section 2b)

| Variable | Default | Meaning |
|---|---|---|
| `QUESTION_PLANNER` | `1` | A model writes the idea's research questions; `0` uses the catalogue only |
| `DECISION_PLANNER` | `1` | Ask questions in order of how much their assumptions can change the verdict |
| `DECISION_STOP` | `0` | `1` skips questions that can no longer change the verdict (faster, less coverage) |
| `VERIFY_DECISIVE` | `1` | Judges re-read the findings that move the verdict |
| `SECOND_JUDGE_MODEL` | empty | A different model as the second judge (e.g. `qwen2.5:14b-instruct`) |
| `SKEPTIC` | `2` | Red-team investigations of the most decisive assumptions (`0` = off) |
| `CONSISTENCY_SAMPLES` | `3` | Samples for the most decisive questions (`1` = off) |
| `CONSISTENCY_QUESTIONS` | `2` | How many questions get sampled |
| `ESCALATE_MODEL` | empty | Larger model for questions the main model could not answer |
| `LESSONS` | `1` | Read and write query lessons in `.cache/lessons.json` |
| `CACHE_TTL_HOURS` | `24` | How long search results stay cached; raise it to freeze the evidence for comparisons |

**Tools**

| Variable | Default | Meaning |
|---|---|---|
| `BRAVE_API_KEY` | empty | Enables Brave Search for `web_search` |
| `SEARXNG_URL` | empty | Enables a SearXNG instance for `web_search` |
| `DISABLED_TOOLS` | empty | Comma-separated tools to hide, e.g. `web_search` |
| `OFFLINE` | `0` | `1` disables all network tools |

## Setting up Ollama with the script

`scripts/setup_ollama.sh` (macOS and Linux) does the local-model setup and is safe to re-run:

| Step | Detail |
|---|---|
| Disk check | refuses to start if free space is below the model's estimate |
| Install | skips if Ollama exists; macOS uses Homebrew if present, else the official zip with `codesign` and Gatekeeper checks, never overwriting an existing app; Linux downloads the official installer, prints its hash and runs it after confirmation |
| Server | reuses a running server, else starts one and waits up to 60 s |
| Model | `ollama pull` unless already pulled |
| Verify | sends a test request to the OpenAI-compatible endpoint |
| Configure | creates `.env` from `.env.example` (an existing one is backed up to `.env.bak`) |

Flags: `--dry-run`, `--model NAME`, `--fast-model NAME`, `--yes`, `--no-pull`, `--disable-web-search`.

## Choosing a model

| Model | What to expect |
|---|---|
| qwen2.5:7b-instruct (default) | Follows the schemas reliably; about 20 minutes per run on a laptop |
| 3B models | Faster, but cite and follow question scope less reliably; more findings are rejected by the checks |
| 14B and larger | Better reading of evidence; slower on a laptop, comfortable on a lab GPU |

vLLM, llama.cpp (`llama-server`) and LM Studio all expose `/v1/chat/completions`; set `LLM_BASE_URL` and `LLM_MODEL`.
To compare wall-clock time and loaded memory before a long run:

```bash
.venv/bin/python scripts/bench_models.py --models qwen2.5:3b-instruct qwen2.5:7b-instruct
```

Every run records token estimates, model seconds and the largest prompt in `run_info` of its JSON.

**Main and fast model.** Most calls (coordinator, brief, competitor candidates and profiles, analysts, review,
fact-checker) are extraction and use the fast model; the competitor summary uses the main model. With one model for
both (the default) nothing is swapped in and out of memory.

## Comparing models

`startup_cofounder/models.py` lists twelve open-weight models with their Ollama tags, sizes and licences: Qwen 2.5
(3B, 7B, 14B), Qwen 3 8B, Llama 3.2 3B and 3.1 8B, Mistral 7B, Gemma 2 9B and 3 12B, Phi-4 mini, Granite 3.3 8B and
OLMo 2 7B. Any tag works as `LLM_MODEL`, `SECOND_JUDGE_MODEL` or `ESCALATE_MODEL`.

```bash
.venv/bin/python scripts/compare_models.py --print-pull --models all       # pull commands and sizes (~58 GB total)
.venv/bin/python scripts/compare_models.py --models families --pull        # pull what is missing, then compare
.venv/bin/python scripts/compare_models.py --models sizes small --second-judge qwen2.5:14b-instruct
.venv/bin/python scripts/compare_models.py --summarize outputs/a.json outputs/b.json   # score saved runs
```

Sets: `local` (7B, 14B), `sizes` (Qwen 3B/7B/14B), `families` (one model per family at 7-9B), `small` (3-4B), `all`.
Each model runs the full pipeline on the same idea with the search cache frozen (`CACHE_TTL_HOURS=720`), so every
model reads identical web evidence; lessons are off. Results: `eval/model_comparison.md` and `.json`, memos in
`outputs/compare/`. Models that are not pulled are skipped and listed. For per-call speed and memory on a GPU:
`scripts/bench_models.py --realistic --models <tags>`.

## Search providers

`web_search` tries providers in order and falls through on error or empty results:

1. **Brave** if `BRAVE_API_KEY` is set.
2. **SearXNG** if `SEARXNG_URL` is set (its `settings.yml` must allow the `json` format).
3. **`ddgs`** (DuckDuckGo, keyless); may be rate-limited.
4. **DuckDuckGo HTML**, last resort.

`news_search` (Google News RSS), `wikipedia`, `hn_search` and page fetching need no keys. Every result is cached for
24 hours in `.cache/`.

## One-click runs (macOS)

`scripts/run-one-hour.command` opens the web app with the settings used for the reported 7B runs (60-minute ceiling,
45 searches, 16 page reads, 4,096-token context). `scripts/run-smoke-test.command` runs a short `--smoke` check on
the climbing idea and writes `outputs/smoke-<time>.md`. Both keep the Mac awake while they run.

## Resuming interrupted runs

Each finished stage is saved to `.cache/runs/<key>.json`; run the same command again to resume. The key covers the
idea, workflow, backend, models, offline flag and `DISABLED_TOOLS`. `--fresh` forces a clean run.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `LLM call failed ... Is your model server running` | Start it (`ollama serve`); check `LLM_BASE_URL` and that `LLM_MODEL` is pulled |
| Run labelled partial | `RUN_MINUTES` was reached; raise it or rerun the same command to resume |
| Rerun returns instantly with old results | It resumed a finished run; use `--fresh` |
| Most questions "insufficient" | Offline, no network, or search blocked; set a search provider |
| Many requests "may exceed the context window" in `run_info.llm` | Set `LLM_CONTEXT_TOKENS` to the server's real window (or raise `OLLAMA_CONTEXT_LENGTH`) |
| `web_search` returns nothing | Free search was rate-limited; wait, or set `BRAVE_API_KEY` / `SEARXNG_URL` |
| Stale results | Delete `.cache/` |
| `.env` value ignored | A real environment variable of the same name wins; inline comments need a space before `#` |
