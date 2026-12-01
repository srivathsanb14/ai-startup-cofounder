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
 idea ─► read the idea ─► find competitors ─► 9-14 research questions ─► check the evidence ─► decide ─► memo
         (model)          (model + search)    (one small model call       (code)                 (code)
                                               each, searches for and
                                               against the idea)
```

Small, schema-constrained calls to **Qwen 2.5 7B Instruct** (open weights, run locally with Ollama, about 5 GB of
memory). Code does the searching, the validation, the arithmetic, the verdict and the experiments. Plain Python, no
agent framework; every stage is checkpointed. Architecture: an orchestrator runs nine narrow agents (coordinator,
brief, research planner, competitor extractor, profiler, summariser, fact-checker, question analyst, question critic);
only the research planner steers a loop, and code validates each action it proposes. Agent roster and control flow:
[docs/REPORT.md](docs/REPORT.md#3-agent-architecture). Details: [docs/DESIGN.md](docs/DESIGN.md).

## Results

On the climbing idea with the 7B model: 0 of 43 cited sources off topic, every memo number traced, 3 experiments with
thresholds, 22 minutes on an 8 GB laptop. Two evidence levels were still overstated. An ablation with Qwen 2.5 3B
on the same code was 4x faster but scored 12/27 against 20/27 and accepted two unsupported claims.
Details and caveats: [docs/EVALUATION.md](docs/EVALUATION.md).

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
| `tests/` | 98 tests, no network or model needed (`pytest -q`) |
| `eval/` | Validator benchmark, demo cases on existing businesses, gold labels, an example memo |
| `scripts/` | Ollama setup, model benchmark, context measurement, one-click run scripts |
| `docs/` | [REPORT](docs/REPORT.md), [DESIGN](docs/DESIGN.md), [CONFIGURATION](docs/CONFIGURATION.md), [EVALUATION](docs/EVALUATION.md) |
| `outputs/` | Example run of the climbing idea (memo, appendix, JSON); new runs are git-ignored |
| `presentation/` | Final slides, demo video, project report (Word) |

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
