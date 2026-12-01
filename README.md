# AI Startup Co-Founder

**A founder decision memo from a one-line business idea: researched on the open web, checked by code, free to run on
a laptop.**

*AI Agents for Engineers, Fall 2026, project #39. Team Agents of Chaos: Owen Liston, Jacob Barry,
Srivathsan Badrinarayanan, Jimmy Wang.*

You type: *"A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners"*.
You get a 2-4 page memo: a recommendation (proceed / validate first / modify / stop) with the conditions that would
change it, what the evidence says about customers, competitors, market, feasibility and economics, and two or three
cheap experiments with pass/fail thresholds. Every claim links to its source passage; every number is traced to
validated data.

> Preliminary desk research: it tells a first-time founder which assumptions to test first. It does not replace
> talking to customers.

## How it works

```
 idea ─► clarify ─► brief ─► competitors ─► question planner ─► decision planner ⇄ analysts ─► skeptic ─► judges ─► decide ─► memo
        (founder)  (model)   (model+search)  (model writes,       (code: most          (model)    (model)    (7B+14B)  (code)
                                             code checks)         pivotal next)                                       ▲        │
                                                                                                                      └────────┘ experiment results (founder)
```

Small, schema-constrained calls to **Qwen 2.5 7B Instruct** (open weights, run locally with Ollama, 4.8 GB of
memory). Code does the searching, the validation, the arithmetic, the verdict and the experiments. Plain Python, no
agent framework; one model server, every stage checkpointed.

**Agentic layer.** A *question planner* (a model) writes the idea's research questions and code checks them; a *decision planner* asks next about whichever assumption could still flip the verdict and
re-ranks after every answer; the most decisive questions are sampled three times and kept only where samples agree;
a *skeptic* agent searches for evidence against the top assumptions; *two judges* (7B and an optional 14B) re-read
every finding that moves the verdict, with a hidden control item; a larger model can take over questions the main
one cannot answer; *lessons* from earlier runs steer searches; and the *founder* answers clarifying questions before
research and feeds experiment results back into the verdict (`python -m startup_cofounder.update`). Agent roster,
control flow and instances: [docs/REPORT.md](docs/REPORT.md#3-agent-architecture), [docs/DESIGN.md](docs/DESIGN.md).

## Results

On the climbing idea, a full 7B run met 4 of 5 goals: 0 of 43 cited sources off topic, every memo number traced, 3
experiments with thresholds, 22 minutes on an older 8 GB laptop (about 5 minutes on an Apple M5). It missed "no false
claims": two evidence levels were overstated. On frozen evidence, the agentic layer left the answer rate unchanged
(2 of 12 vs 2 of 11) but changed which findings count: the judges corrected one overstated assumption and missed one.
3B vs 7B: 12 vs 20 of 27 on our rubric; 7B vs 14B: 14B kept the right competitors but answered fewer questions in
twice the time. Details and caveats: [docs/EVALUATION.md](docs/EVALUATION.md), [eval/model_comparison.md](eval/model_comparison.md).

The project report is in [docs/REPORT.md](docs/REPORT.md) (Word copy in [presentation/](presentation/), with the slides
and a 60-second demo recording). An example run of the climbing idea is in [outputs/](outputs/).

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
scripts/setup_ollama.sh --model qwen2.5:7b-instruct   # installs Ollama, pulls the model, writes .env (--dry-run to preview)
```

```bash
streamlit run app.py                                   # web app: progress, recommendation, questions, experiments
python -m startup_cofounder "A subscription service matching small restaurants with local farms"
```

The command line writes `outputs/<idea>.md` (memo), `-appendix.md` (evidence) and `.json` (all data).
No model? `--mock --offline` runs the whole workflow with a placeholder model to show the report structure.

```
python -m startup_cofounder "idea" [--mock] [--offline] [--fresh] [--model NAME] [--fast-model NAME]
                                   [--base-url URL] [--minutes N] [--out PATH] [--smoke]
python -m startup_cofounder.regenerate outputs/<idea>.json [--with-model]   # re-render a saved run
```

Web search works without keys (DuckDuckGo); `BRAVE_API_KEY` or `SEARXNG_URL` make it more reliable. All settings:
[docs/CONFIGURATION.md](docs/CONFIGURATION.md).

## Repository

| Path | Contents |
|---|---|
| `startup_cofounder/` | The workflow (module map in [docs/DESIGN.md](docs/DESIGN.md#6-modules)) |
| `app.py`, `.streamlit/` | Streamlit app |
| `tests/` | 123 tests, no network or model needed (`pytest -q`) |
| `eval/` | Validator benchmark (incl. judges), model comparison table, demo cases on existing businesses, gold labels |
| `scripts/` | Ollama setup, per-call GPU benchmark (`bench_models.py`), whole-run model comparison (`compare_models.py`), one-click run scripts |
| `docs/` | [REPORT](docs/REPORT.md), [DESIGN](docs/DESIGN.md), [CONFIGURATION](docs/CONFIGURATION.md), [EVALUATION](docs/EVALUATION.md) |
| `outputs/` | Example run of the climbing idea (memo, appendix, JSON); new runs are git-ignored |
| `presentation/` | Final slides (.pptx and a PDF backup), demo video, project report (Word), presenter guide (script, speakers, timing, Q&A, checklist) |

## Course deliverables

| Proposal | Where |
|---|---|
| Market research and competitive landscape (top players) | Question analysts; competitor identity agent (memo sections 2-4) |
| Organisational structure, startup and operating costs | Stage scenarios: solo founder, part-time team, venture-backed team (memo section 5) |
| Revenues and profits over time | Contribution per user, break-even, sensitivity; a projection only when inputs are evidence-based |
| Coordinator dividing the idea into tasks | Coordinator, research-planning agent and question catalogue |
| Report backed by evidence, facts separated from estimates | Evidence ledger, claim statuses, publication gate |
| Demo on existing businesses | `eval/demo_cases.py` |
| Open-source models and free tools | Qwen 2.5 via Ollama; DuckDuckGo, Google News RSS, Wikipedia, Hacker News |

## Limitations

- Checks are mostly lexical: they catch missing citations, numbers absent from the source and off-topic pages, not a
  claim that reuses the right words but misreads the source.
- Free search is thin for local questions (how many climbers in Pittsburgh); the memo then gives a counting method.
- Economics defaults are labelled rules of thumb until the founder's own numbers replace them.
- A 7B run takes about 20 minutes on a laptop. Results are cached for 24 hours in `.cache/`.

Course project for *AI Agents for Engineers*, Carnegie Mellon University. Open-source models and free data sources
only.
