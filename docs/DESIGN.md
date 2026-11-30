# Design

How the workflow turns a one-line idea into a decision memo, what the model does, what code guarantees, and how to
extend it.

## 1. Principle: small model calls, code owns the rest

A plain-Python orchestrator (`pipeline.py`, no LangChain or LangGraph) makes small, schema-constrained model calls.
Models only propose JSON. Code owns tools, sources, budgets, validation, arithmetic, the verdict and the report.

**Why.** The target is a free run on a student laptop: Qwen 2.5 7B Instruct through Ollama (open weights, about 5 GB
of memory, a 4,096-token context). A model that size handles one narrow task well and loses track of large ones, so
every call answers one question from at most six pieces of evidence, and every number is computed in code.
**Trade-off:** code can check words and numbers, not meaning (section 4.6).

Frameworks behind the questions and the verdict: Y Combinator's idea-evaluation questions, Sequoia's business-plan
outline and Strategyzer's assumptions mapping (test the important assumptions with the least evidence first).

## 2. Workflow

| Step | Module | Model calls | What code guarantees |
|---|---|---|---|
| Coordinator | `pipeline._plan` | 1 | A research frame (category, customer, payer, geography) used to score every source |
| Read the idea | `brief.py` | 1 | The founder's words are kept: a restatement that adds concept-changing words is rejected and flagged; geography and exclusions only if the founder stated them. Code builds the assumptions map (desirability, viability, feasibility; about 9 hypotheses, ranked by importance) |
| Find competitors | `pipeline._competitors`, `identity.py`, `competitors.py` | 1-2 candidate calls, 1 per profile (`COMPETITOR_PROFILES`), 1 summary, 1 batched claim check | Names must appear in the evidence; a competitor is verified only when sources show its name with the product category; relation is direct / substitute / adjacent / irrelevant / unresolved |
| Question catalogue | `questions.py` | none | 9-14 questions from the brief, plus questions for network products and the business archetype. Each has preferred source types, targeted queries, a disconfirming query, fallback queries and a field check |
| Question analysts | `analyst.py` | 1 per question | Packet of at most 6 items, at most 2 per website; findings validated (section 4); "answered" only with independent support |
| Question review and repairs | `analyst.review_answers`, `pipeline._run_questions` | 1 + up to `QUESTION_REPAIRS` | The weakest important questions are re-asked with different source types; a repair is kept only if it measurably improves |
| Economics | `economics.py` | none | All arithmetic (section 5) |
| Synthesis | `synthesis.py` | none | Evidence level per hypothesis, cross-question checks, 3-5 key findings, a conditional verdict, 2-3 experiments |
| Report | `report.py`, `memo.py`, `render.py` | none | 7-section memo and appendix built from validated data; consistency check and publication gate |

A typical 7B run makes 20-30 model calls. Retrieval is not a model call.

**Research loop.** The competitor step runs a bounded loop: seed searches, the relevance gate, deterministic
reformulation when nothing relevant comes back, and at most `PLANNER_STEPS` model-proposed actions
(`search` or `fetch`), each validated by code. Analysts have no planner: code runs the question's own queries, reads
the most relevant page in full and builds the packet. Nothing a model writes is executed; retrieved text is framed as
untrusted data and instruction-like phrases are removed (`relevance.neutralize`).

**Context window.** `tokens.py` caps each role's reply (450 tokens for an analyst, 700 for the coordinator) and fits
the prompt into what is left, by whole evidence items. Each run records its largest prompt and any request that may
exceed the window (`run_info.llm`).

**Budgets and checkpoints.** `RUN_MINUTES` is a ceiling: research stops early enough to finish the report and the
run is labelled partial. Searches and page reads are capped per step and per run. Every finished stage is saved to
`.cache/runs/<key>.json`; re-running the same command resumes.

**Experiments.** Code, not the model, writes the experiments: it picks the most important hypotheses with the least
evidence and fills a stage-appropriate template (for the climbing idea: pair climbers by hand at one gym for 4 weeks,
$100-300, pass if 30+ climbers a week take part, half find a partner and 30% return in week 3).

## 3. Outputs

| File | Contents |
|---|---|
| `<idea>.md` | Decision memo (2-4 pages) |
| `<idea>-appendix.md` | Brief, assumptions map, every question with queries, packet, findings and validation notes, economics, checks, sources, runtime |
| `<idea>.json` | Everything, including the trace of every model call and search |

`python -m startup_cofounder.regenerate <run>.json` re-renders a saved run without searches or model calls
(`--with-model` lets the local model re-read the saved evidence).

## 4. Evidence checks

Everything between a web page and a sentence in the memo.

1. **Evidence ledger** (`evidence.py`). Every result gets an id (`E1`, `E2`, ...); passages from fully read pages are
   registered too, so a finding is checked against the exact passage it cites.
2. **Relevance gate** (`relevance.py`). Sources are scored against the research frame (core category words, the
   customer's need, the founder's place, the date). Irrelevant sources never enter a prompt.
3. **Competitor identity** (`identity.py`). A shared name is not an identity (a hotel called KAYA is not a climbing
   app). Entities are merged by official domain. Only verified direct competitors and substitutes set the price.
4. **Finding validation** (`analyst.py`, `claims.py`, `validators.py`). Each finding becomes a claim with the best
   supporting sentence and a status (supported, partially supported, unsupported, contradicted, explicit assumption):

   | Check | Rule |
   |---|---|
   | Backed by its source | numbers and wording must appear in the cited text; the lexical screen alone never reaches "supported" |
   | Independent | support only from a company's own site is a `vendor_claim`; a single website is downgraded |
   | Answers the question | the finding must mention what the question asks for; a claim about paying must cite text about money |
   | Right place | a local question's finding must be about the founder's place, otherwise context only |
   | Right subject | a customer finding about an existing product's users moves to the competition analysis |

   A question is *answered* only with at least one supported finding from an independent source.
5. **Report checks.** The publication gate requires every number in the memo to appear in validated data; the
   consistency check flags phrases such as "validated pricing" that the computed results do not support. Competitor
   claims also get one batched fact-checker call, with a control item: if the model accepts it, the batch's upgrades are ignored.
6. **What the checks cannot do.** Support and relevance checks are mostly lexical: they cannot prove a claim is true
   or catch a misreading that reuses the right words. The model assigns each finding's stance; code does not verify
   it. Measured accuracy: [EVALUATION.md](EVALUATION.md).

## 5. Economics

For an idea-stage startup the useful questions are what it costs to build and run lean, what one paying user
contributes, how many users cover the costs, and how much money reaches the next milestone.

**Price**, in order of preference: willingness-to-pay evidence; the median price of verified direct competitors and
substitutes (labelled as not evidence of willingness to pay); a placeholder ($8/month consumer, $49/month business).
One-time and per-session prices are skipped.

| Assumption | Consumer | Business |
|---|---|---|
| Paying share of active users | 4% (2-8%) | 100% |
| Payment fee | 15% (app store) | 3% |
| Variable cost | $0.10 per active user per month | $3 per account per month |

| Scenario | MVP cash | MVP time | Monthly costs | Experiment budget |
|---|---|---|---|---|
| Solo founder, bootstrapped (base for idea / prototype stage) | $1,500 | 10 weeks | $150 | $600 |
| Part-time team with a contractor | $15,000 | 8 weeks | $600 | $2,000 |
| Venture-backed team | $40,000 | 12 weeks | $24,000 | $10,000 |

```
contribution per paying user  = price x (1 - fee) - variable cost / paying share
break-even paying users       = monthly costs / contribution
break-even active users       = break-even paying users / paying share
funding to the next milestone = MVP cash + monthly costs x (MVP months + 6) + experiment budget
```

The memo flags a borrowed or placeholder price, free alternatives, an unknown local market, a break-even above
5,000 active users in one place or above 20% of a counted market, and negative contribution. A five-year cohort
projection appears only when price and market count are evidence-based (or `ILLUSTRATIVE_PROJECTION=1`).

## 6. Modules

| Module | Responsibility |
|---|---|
| `pipeline.py` | Orchestrator, `Assessment` data, competitor step, question loop, checkpoints |
| `brief.py`, `archetypes.py`, `questions.py` | Idea brief and assumptions map, business archetype, question catalogue |
| `analyst.py` | Evidence packets, analyst call, finding validation, question review |
| `identity.py`, `competitors.py` | Competitor names, identity, relation |
| `relevance.py`, `research.py`, `retrieval.py`, `passages.py` | Relevance gate, research loop, search, BM25 passages |
| `claims.py`, `evidence.py`, `validators.py` | Claims, evidence ledger, credibility and independence, publication gate |
| `economics.py`, `synthesis.py` | Economics; hypotheses, checks, verdict, experiments |
| `report.py`, `memo.py`, `render.py`, `regenerate.py` | Report model, Markdown, re-rendering saved runs |
| `llm.py`, `extract.py`, `tokens.py`, `schemas.py`, `jsonutil.py` | Model clients, schema-constrained calls with repair, token budgets |
| `budget.py`, `checkpoint.py`, `config.py`, `metrics.py`, `text.py` | Time budget, checkpoints, settings, run metrics, formatting |
| `tools/` | Web, news, Wikipedia and Hacker News search; page fetch; cache and offline mode |

## 7. Extending

**Add a research question.** Append a `Question` in `questions.catalog` (built only from brief fields, so it works for
any idea): topic, hypotheses, preferred source types, seed, disconfirming and fallback queries, `extract`, and a
`must` regex (reuse `MONEY`, `COMPLAINT`, `CHANNEL`, ...). Set `local=True` for place-specific questions and
`vendor_ok=True` when official pages are the right source. No other code is needed.

**Add a tool.** Write a function in `tools/search.py` returning `ToolResult(sources=[...])` via `Http.get` (so caching
and offline mode work), register it in `ALL_TOOLS`, and use it in question queries. Tools never raise.

**Use another model server.** Implement `chat(messages, temperature=None, json_mode=False, schema=None) -> str` and
pass it as `Pipeline(config, llm=..., fast_llm=...)`, or add a branch in `llm.build_llm`.

**Tests.** Test deterministic code directly; test the workflow with `MockLLM` subclasses and stubbed tools
(`tests/stubweb.py`). `pytest` never reaches the network or a real model.

**Debug a run.** The appendix shows every question's queries, packet, findings and why each was accepted or
rejected; the JSON `trace` lists every call in order; `run_info.llm` shows prompt sizes.
