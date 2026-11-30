# Evaluation

What we measured, how to rerun it, and what the results do and do not show.

## 1. Results on the climbing idea

*"A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym,
availability, experience and discipline."* Full live runs on an 8 GB MacBook, 45 searches and 16 page reads per run,
4,096-token context.

**Against the project's goals (Qwen 2.5 7B):**

| Goal | Result | |
|---|---|---|
| Only relevant sources | 0 of 43 cited sources off topic | met |
| Every number traces back | every memo number passed the publication gate | met |
| Clear experiments | 3 experiments, each with pass/fail thresholds | met |
| Under 30 minutes | 22 minutes, 26 model calls | met |
| No false claims | 2 overstated evidence levels (competitor pages taken as proof of the customer problem) | missed |

The report recommended *validate first*: climbers already find partners through Reddit threads and Meetup groups;
willingness to pay had no evidence and was reported as such; a solo founder needs about 35 paying (873 active) users
to cover $150 a month; the first experiment pairs climbers by hand at one gym for four weeks.

**Ablation: model size (Qwen 2.5 3B vs 7B, same code and settings):**

| | 3B | 7B |
|---|---|---|
| Rubric score (9 dimensions, 0-27) | 12 | 20 |
| Partner-finding competitors found | 1 | 6 |
| Claims its sources do not support | 2 | 0 (answered "insufficient"), though 2 evidence levels overstated |
| Experiments with thresholds | 1 | 3 |
| Run time / model calls | 5 min / 25 | 22 min / 26 |

Rubric dimensions (0 = wrong or misleading, 3 = specific and evidenced): understanding of the idea, customer and
problem, competitors, market evidence, feasibility, financial realism, business reasoning, actionability, clarity.

**Caveats.** One run per model, one idea, scored by the team. The two runs used live search 14 minutes apart, so the
evidence differs as well as the model. Treat the comparison as a first look, not "7B is better in general".

**Example failure.** In the 3B run the report said "climbers in Pittsburgh are willing to pay", citing a Reddit post
from someone looking for outdoor climbing partners. It passed every check: on topic, local, cited. A rule now rejects
a claim about paying whose cited text never mentions money, but in general the checks match words, not meaning.

**Other limitations seen in these runs.** Repairs rarely improved a question (0 of 4); free search returned little
for local market counts, feasibility and competitor complaints; results may not generalise beyond this idea (a second
concept, `eval/examples/`, was run on stub data only).

## 2. Automated tests

```bash
pytest -q
```

98 tests, no network or model: evidence ledger and relevance gate, competitor identity, finding validation and
question fit, economics, synthesis and verdict, publication gate, token fitting, time budget, checkpoints and resume,
regenerating saved runs, and the full workflow with scripted models (including models that return invalid JSON, cite
the wrong company or describe a product instead of customers). Two saved real runs in `tests/fixtures/` are used as
regression inputs.

## 3. Validator benchmark

```bash
python eval/validator_benchmark.py                               # code layers, seconds
python eval/validator_benchmark.py --model qwen2.5:3b-instruct   # also the model fact-checker (needs Ollama)
```

Hand-labelled cases from real runs (`eval/gold/validator_gold.json`). A false accept lets a bad source or claim
through; a false reject throws away a good one.

| Layer | Cases | Accuracy | False accept | False reject |
|---|---|---|---|---|
| Relevance gate | 25 | 1.00 | 0 | 0 |
| Source type | 15 | 1.00 | - | - |
| Claim support, code only | 16 | 0.75 | 4 | 0 |
| Claim support, code + model check | 16 | 0.81 | 3 | 0 |
| Claim support, as published | 16 | 0.94 | 1 | 0 |
| Competitor identity | 11 | 0.91 | 0 | 1 |

The labels were written by the team; extend them as you inspect more runs.

## 4. Demo cases on existing businesses

```bash
python eval/demo_cases.py                    # all cases, configured model, live web
python eval/demo_cases.py --only zoom        # one case
python eval/demo_cases.py --mock --offline   # harness check only
```

Each idea is described generically (the company is never named); the harness checks whether the workflow
rediscovers the known market.

| Case | Idea given | Known competitors |
|---|---|---|
| airbnb | online marketplace for renting spare rooms and homes | booking, vrbo, expedia, hotels, hostel |
| duolingo | mobile app teaching languages with short gamified lessons | babbel, rosetta, busuu, memrise, duolingo |
| zoom | video-calling app for remote teams | zoom, teams, meet, webex, slack |
| uber | ride-hailing app connecting passengers and drivers | uber, lyft, bolt, didi, grab |

Metrics in `outputs/eval-results.json`: `competitor_recall`, `top3_known_hits`, `top3_confirmed_in_sources`,
`questions_answered`, `supported_findings`, `sources`, `verdict` (for a proven business, "proceed" or "validate first"
is expected), `agent_errors`, `minutes`. Low recall can be a search problem (never retrieved) or an identity problem
(retrieved but not verified); the appendix shows which. Results vary with the search provider and the 24-hour cache.

To add a case, append to `CASES` in `eval/demo_cases.py` with a generic idea and lowercase competitor names.

To compare models before a long run: `python scripts/bench_models.py --models qwen2.5:3b-instruct qwen2.5:7b-instruct`.
