# AI Startup Co-Founder: Project Report

*AI Agents for Engineers, Fall 2026, project #39. Team Agents of Chaos: Owen Liston, Jacob Barry,
Srivathsan Badrinarayanan, Jimmy Wang. A Word copy is in
[presentation/](../presentation/Project_Report_AI_Startup_CoFounder.docx).*

## Summary

AI Startup Co-Founder turns a one-line business idea into a 2-4 page decision memo: free, on a laptop, in about five
minutes on a current laptop GPU. Agents propose and code decides. A question-planner model writes the research
questions for the idea; a code planner asks first whichever question could still change the verdict; analyst models
read the evidence; a skeptic and two judge models challenge the findings that matter; and code computes every
number, the verdict and the experiments. Every claim links to the passage it rests on.

On our worked example, a climbing-partner app in Pittsburgh, a full Qwen 2.5 7B run met 4 of our 5 success goals and
missed the one that matters most: two evidence levels were overstated. On frozen evidence, the agentic layer did not
raise how many questions were answered, but it changed which findings count: the judges corrected one overstated
assumption and missed another. Model size matters: 3B scored 12/27 against 7B's 20/27 on our rubric, and on frozen evidence 14B picked the right competitors but answered fewer questions in twice the time. The
remaining weakness is meaning, not structure: small models reading short passages still misjudge what a source
supports.

## 1. Problem and goal

**The problem.** Turning an idea into something testable takes research a new founder rarely knows how to do.
Evidence is scattered across forums, app stores, vendor sites and news. It is unclear which assumption could sink the
idea. A chatbot gives a confident answer with no sources, which cannot be checked.

**Who it matters to.** First-time founders: engineers, designers and students with an idea, little business training,
and about a month to decide whether to pursue it. Their question is *"Is this worth the next month of my life?"* A
wrong yes costs them a month; a wrong no costs them the idea.

**What success looks like.** A quick first pass a founder can trust and act on. We turned that into five goals we can
check on every report:

| Goal | Measured as |
| --- | --- |
| Only relevant sources | no off-topic page cited |
| Every number traces back | each memo number is found in the validated data |
| No false claims | every claim is backed by its cited source |
| Clear experiments | each experiment has a pass/fail threshold |
| Under 30 minutes | on an 8 GB laptop with free tools |

The memo is preliminary desk research: it tells the founder which assumptions to test first. It does not replace
talking to customers.

## 2. Solution

The founder types one line; the system returns a decision memo whose every claim can be checked. It researches like an
analyst, checks before it claims, and ends in a decision with cheap experiments. It runs on an open model and free
search, so it costs nothing to use.

![The model reads and writes; code checks and decides](report/workflow.png)

The model only reads sources and writes short structured answers. Code runs the searches, validates every finding,
does the arithmetic, picks the verdict and writes the experiments. The orchestrator is plain Python with checkpoints,
no agent framework.

## 3. Agent architecture

The system is an **orchestrator-workers** design with a **decision-driven planner**. A plain-Python orchestrator
(`pipeline.py`) runs the stages. Inside them, twelve narrow agent roles each do one job through a single,
schema-constrained model call. Between questions, a code planner decides what to research next by asking which
assumption could still change the verdict. Agents propose; code decides. No agent calls a tool, writes a number or
picks the verdict itself.

![Agent flow: the idea passes through four stages of agents (white), code (grey) and the founder (orange) to the memo; amber arrows are the loops](report/architecture.png)

Read the figure left to right. White boxes are model agents, grey boxes are plain code and orange boxes are the
founder. The amber arrows are the loops: the research planner proposing actions that code validates; the decision
planner re-ranking the questions after every answer; and the founder's experiment results flowing back into the
verdict. Underneath, the evidence ledger is the one store every stage reads from and cites, and lessons from earlier
runs steer where searches go.

**The agents.** Each role has its own mission, JSON schema and reply cap (`tokens.py`). It sees only what code gives
it, and code checks its output before anything else uses it.

| Agent | Sees | Returns (reply cap) | What code does with it |
| --- | --- | --- | --- |
| Coordinator | the idea | research frame: category, customer, payer, place, keywords (700 tokens) | scores every later source against this frame |
| Brief agent | the idea | restatement, customer, payer, place (400) | rejects added concepts such as "dating"; builds about 9 ranked hypotheses |
| Research planner | the question, queries tried, top 10 results | one action: `search`, `fetch` a listed result, or `finish` (220) | validates the action, then runs it or refuses it (see below) |
| Candidate extractor | relevant search results | competitor names (320) | keeps a name only if it appears in the evidence |
| Profiler (up to 4) | evidence about one name | description, pricing, findings (650) | verifies identity: the name must appear with the product category; merges by domain |
| Landscape summariser | verified profiles only | summary, white space (350) | not called at all if no competitor is verified |
| Fact-checker | up to 5 claims with their passages, plus a hidden control | supported / partly / unsupported per claim (450) | ignores the whole batch if it accepts the control |
| Question planner | the brief, the assumptions map, the catalogue's draft questions | this idea's questions, each with an assumption, two searches and one search against (1,400) | accepts a question only if it names a real assumption, reads as a question and has two usable searches; keeps the catalogue's checking rules; anything missing falls back to the catalogue |
| Question analyst (9-14) | one question, at most 6 evidence items | answer, findings with evidence ids, unknowns (450) | validates every finding (section 6); "answered" needs independent support |
| Question critic | all questions with their answers | does each answer address its question? (350) | queues up to 3 repairs, the most decisive first |
| Skeptic (2) | a question built to look for evidence *against* one decisive assumption, at most 6 items | findings with stance *contradicts* or *neutral* (450) | adds them to that assumption's evidence, so a contested assumption reads "mixed" |
| Judge (1-2 models) | decisive findings: the finding, its exact cited passage, the hypothesis, plus a hidden control | per item: does the passage state it; does it bear on the hypothesis (500) | demotes or neutralises findings by vote; ignores a judge that accepts the control |

**Who writes the questions.** The question planner (a model) writes the research questions for each idea, in its
own terms: belay partners and Pittsburgh gyms rather than "customers" and "venues", each with its own searches. Code
does not invent questions; it checks the planner's: every question must test a real assumption, every decisive
assumption must keep at least one question, and each question inherits the checking rules of the assumption it tests
(what a finding must mention, which sources count, whether it must be local). A built-in catalogue of question
templates is the fallback when the planner fails or leaves an assumption uncovered.

In the latest live run (`outputs/climbing-agentic.*`) the planner proposed 10 questions and code rejected none: 9
replaced catalogue drafts and 1 was new (*"How many adult indoor climbers in Pittsburgh regularly visit the same gyms at
the same times?"*); the drafts for competitor prices, team costs and failed products were kept. The 7B planner rarely
says which draft it improves, and our first matching rule (in order, counting words every question shares) paired two
questions with the wrong drafts in that run. Code now matches all questions at once, best fit first, ignoring words
common to every question, and a replay of the same reply gives the right pairs. Runs with the planner first answered nothing, which led us to two
bugs. The planner's searches were full sentences, and rewritten questions grew the search budget and kept checking
rules written for the old wording; and, separately, the self-consistency vote erased good answers (below). After
fixing both, on frozen evidence, the planner-off run answered 1 of 12 questions (2 usable findings) and the planner-on
run 2 of 12 (4). One run each, so a first look, but the model-written questions no longer cost answers.

**Control flow: four loops, each bounded and each with code in charge.**

1. **Decision loop (code).** The verdict is a fixed rule over the evidence level of five decisive assumptions
   (problem, switching, cold start, payment, market size). Before each question, `decision.py` computes each
   assumption's *pivotality*: the share of possible outcomes of the other unresolved assumptions in which resolving
   this one flips the verdict (a Banzhaf index). The next question is the one informing the most pivotal assumption;
   scores are recomputed after every answer. The same scores choose which questions are repaired, which are sampled
   three times, and which assumptions the skeptic attacks. An optional stop rule skips questions that can no longer
   change the verdict.
2. **Research loop (model proposes, code validates).** For competitors, the research planner sees what has been
   tried and proposes one action: search, read a listed page, or finish. `validate_action` accepts only a known tool,
   a new query of 3-120 characters with no URLs or control characters, or a public, unread page from the listed
   results, and checks the budget. It stops after 2 steps, when evidence is enough, when the budget runs out, or after
   two invalid proposals in a row.
3. **Repair and escalation loop.** Questions with no usable evidence or that the critic flags are re-asked with other
   source types; a repair is kept only if it measurably improves. When `ESCALATE_MODEL` is set, a larger model
   re-reads packets the main model found nothing in.
4. **Founder loop (weeks, not seconds).** Before research, up to three clarifying questions; after it, the founder
   records experiment results, which become founder-reported evidence, and the verdict is recomputed by the same
   rule (`python -m startup_cofounder.update`, or the form in the app).

The analysts themselves have no planner: each question already carries targeted queries, a disconfirming query and
fallbacks, so code runs those and hands the analyst a packet.

**How many model instances.** One model server (Ollama) and, by default, one loaded model, Qwen 2.5 7B (4.8 GB),
serve every role. A role is a prompt with its own schema and reply cap, not a separate process: twelve roles are
twelve kinds of call to the same weights. Calls run one at a time because one GPU serialises generation; searches and
page reads run in four parallel threads because they wait on the network. Extra instances are optional and load side
by side in the same server: a second judge (we use Qwen 2.5 14B, 9.5 GB, for a reading by different weights), an
escalation model, and a separate fast model for extraction calls.

**Tools.** `web_search` (Brave, SearXNG or DuckDuckGo), `news_search` (Google News RSS), `wikipedia`, `hn_search` and a
page reader. Only code calls them. Every result is cached for a day so runs can be repeated, and a failing tool
returns an error result instead of crashing the run.

**Memory and state.** The **evidence ledger** is the shared memory: every search result and every passage from a page
read in full gets an id (E1, E2, ...). Agents can cite only ids they were shown, and a finding is checked against the
exact passage it cites. Each finished stage is checkpointed to `.cache/runs/`, so an interrupted run resumes where it
stopped. Every model call, search, rejected action and repair is written to the run's JSON trace.

**Self-correction, at six levels.**

| Level | Mechanism |
| --- | --- |
| Output format | Invalid or cut-off JSON is retried up to 2 times with a request for a shorter answer; the failed reply is not appended, so the prompt never outgrows the context window |
| Answer quality | The question critic flags answers that miss their question; repairs re-ask with other source types, and code keeps a repair only if its status or count of independent findings improves |
| Claim support | The fact-checker re-reads competitor claims against their passages; a control item that supports nothing catches a checker that agrees with everything |
| Decisive findings | Two judges (7B and 14B) re-read every finding that moves an evidence level, on the finding, its exact passage and the hypothesis; votes can demote it or neutralise its stance |
| Agreement | The most decisive questions are answered three times; a finding survives only if a majority of samples contain it |
| One-sided reading | The skeptic searches only for evidence against the most decisive assumptions |

**Guardrails.** Web text is wrapped as untrusted data, and instruction-like phrases are removed before it reaches a
prompt (`relevance.neutralize`). Nothing a model writes is executed. Each run has caps of 45 searches and 16 page
reads, plus a time ceiling that stops research early enough to still write the report.

**In a recorded agentic run** (`outputs/ab-agentic.json`, 7B with 14B as second judge, 4.4 minutes on an Apple
M5), the model was called 35 times: coordinator 1, brief 1, competitor candidates 2, profiler 4, summariser 1,
fact-checker 1, analysts 20 (the 11 questions, 4 extra self-consistency samples and repairs), critic 1, skeptic 2,
judges 2 (one 7B, one 14B). Before research, the decision planner scored market size as fully pivotal (1.00: a
counted market that is too small flips the verdict to *modify* whatever else is found) and problem, switching and
payment at 0.125 each, so it asked the two questions linked to market size first (the local count, then comparable
companies' costs) and the problem, switching and payment questions next. Both judges passed their control item and changed both findings they checked: *"climbers in Pittsburgh find
partners by posting on local subreddits such as r/climbergirls"* lost its supporting stance (r/climbergirls is not
local), and a finding whose passage did not say what it claimed was demoted to unsupported. The skeptic argued that
climbers already find partners for free on Reddit and Meetup, but stated it as an estimate rather than a cited fact,
so it did not count.

## 4. Agent design: one idea from input to decision

The climbing idea ends in *validate first*, with one cheap experiment to run before building anything. Numbers below
come from the full Qwen 2.5 7B run (22 minutes, 26 model calls); the example searches come from the run recorded in
the demo.

1. **Input.** *"A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on
   gym, availability, experience and discipline."*
2. **Read the idea (model, 1 call).** The model restates the idea; code rejects any restatement that adds
   concept-changing words such as "dating" or "marketplace". Code then builds an assumptions map of 9 hypotheses,
   ranked by importance. The riskiest: the need is real, climbers will pay, and enough of them use one gym at the
   same time.
3. **Find competitors (model + search).** Candidate names must appear in the retrieved evidence, and a name counts
   only when sources show it with the product category. The run kept six partner-finding apps, including Gora,
   onBelay and Mountain Project's partner finder.
4. **Research questions (one model call each).** The idea became 11 questions: customer, money, market and reach,
   build and risk. For *"How do climbers find partners today?"* code searched, among others, "how do you find people
   to climb with reddit" (8 of 8 results relevant) and a disconfirming query, "find people to climb with works fine
   without an app".
5. **Check the evidence (code).** Findings that fail any check are dropped or marked (section 6). The
   partner-finding question was answered: climbers use Reddit threads and Meetup groups. The willingness-to-pay
   question had no usable evidence, so the memo says so instead of guessing.
6. **Economics (code).** With no price evidence, the price is an $8/month placeholder, labelled as such. A solo
   founder with $150 a month of costs needs about 35 paying users (873 active, at a 4% paying share) and about $3,300
   to reach the next milestone.
7. **Decision (code).** *Validate first*: the decisive assumptions (enough climbers in one place; willingness to pay)
   have no independent evidence yet. Proceed if the experiments pass; modify if people use it but won't pay; stop if
   few take part even when it is run by hand.
8. **Action.** Code picks the riskiest untested assumption and fills a test template: pair climbers by hand at one gym
   for 4 weeks, for $100-300. Build the app only if 30+ climbers take part each week, at least 50% of requests find a
   partner, and at least 30% return in week 3.

## 5. Design choice: an open model, run locally, with small calls

We run Qwen 2.5 7B Instruct, an open-weight model, on the founder's own laptop through Ollama, instead of calling a
frontier model such as GPT or Claude over an API. Every call is kept small, and code owns everything else.

**Why open weights rather than a frontier API.** Per-run cost is *not* the main reason. The recorded run used about
21,000 tokens (18,653 in, 2,337 out), which would cost cents at hosted prices. The reasons that matter:

| Reason | Why it matters here | Evidence from this project |
| --- | --- | --- |
| An unlaunched idea is confidential | A founder's idea is their most sensitive asset at this stage. Locally, the idea, the evidence packets and every model reply never go to a model provider, so there are no provider retention or training terms to accept | The model server is `localhost:11434`. What leaves the machine is short keyword search queries and downloads of public web pages |
| A fixed model makes our tests mean something | Hosted models are updated and retired without notice, so a score measured in November may not hold in December. Open weights are a file that does not change | Ollama model ID `845dbda0ea48`. Our ablation, validator benchmark and two saved-run regression tests stay valid, and `regenerate --with-model` re-reads saved evidence with the same model |
| The model's job does not need frontier ability | Each call is narrow extraction: one question, at most 6 evidence items, a short JSON reply. The hard parts (arithmetic, verification, verdict) are done by code, and would have to be even with a frontier model, because frontier models can also miscite sources | In the recorded run, 19 of 19 calls returned valid JSON on the first try, with none cut off and none over the context window. The full 7B run met 4 of our 5 goals |
| Nothing to sign up for | No account, API key, credit card, quota or rate limit. A first-time founder or student can run it many times; we re-ran the climbing idea repeatedly for the demo, the ablation and the tests | Keyless search (DuckDuckGo, Google News RSS, Wikipedia, Hacker News) completes the stack |
| It was our brief | The project proposal committed to "open-source LLMs (Llama/Qwen) with a small tool library" and free tools | README, course deliverables |
| It is a default, not a lock-in | The client speaks the OpenAI-compatible API, so a hosted model is a two-setting change (`LLM_BASE_URL`, `LLM_MODEL`); vLLM, llama.cpp and LM Studio work the same way | `llm.OpenAICompatLLM`; schema-constrained output via `response_format` |

**Why Qwen 2.5 7B among open models.**

| Reason | Detail |
| --- | --- |
| Fits a student laptop | 4.7 GB at 4-bit quantisation, about 5 GB of memory on an 8 GB MacBook; the 14B version is 9.0 GB |
| Permissive licence | Apache 2.0, so a founder can use it commercially |
| Reliable structured output | Fills our JSON schemas consistently, which our checks depend on |
| Big enough | The ablation (section 7) shows the step down to 3B costs a lot: 12 vs 20 of 27, and two unsupported claims accepted |

**What the choice forces.** A 7B model with a 4,096-token context handles one narrow task well and loses track of
large ones. So each call answers one question, sees at most 6 pieces of evidence (at most 2 from any one website), and
returns a short JSON answer (about 450 tokens for an analyst). Temperature is 0.2. Code does all arithmetic, so the
numbers in the memo always add up.

**What we give up.** A frontier model would read meaning better, and that is exactly where we fail: code checks words,
numbers and places, not meaning, and the 7B run overstated two evidence levels (section 8). The jump from 3B to 7B
suggests quality keeps rising with model size. A hosted model would also be faster than 22 minutes on a laptop. We have
not measured a frontier model. The fair test is the same frozen evidence run through 7B and a hosted model. If that
shows a large gain, the best use is narrow: an optional hosted check on the few decisive findings, with the founder's
consent, while the default stays local.

**What a run costs.** Measured on an Apple M5 laptop (10-core GPU, 24 GB unified memory); Ollama runs the model
entirely on the GPU.

| | Without the agentic layer | With it (7B + 14B judge) |
| --- | --- | --- |
| Model calls | 25 | 35 |
| Tokens (in + out, as counted by the server) | 27,024 | 42,457 |
| Wall time | 3.5 min | 4.4 min |
| Share of time spent in the model | 78% | 93% |
| Money | $0 | $0 |

| One analyst-sized call (783 prompt tokens) | Qwen 2.5 7B | Qwen 2.5 14B |
| --- | --- | --- |
| Memory | 4.8 GB | 9.5 GB |
| Reading the prompt | 576 tokens/s | 282 tokens/s |
| Writing the answer | 27 tokens/s | 14 tokens/s |
| Seconds per call | 7.6 | 12.8 |

The earlier 22-minute figure was measured on an older 8 GB MacBook; the same work takes about 4 minutes on the M5.
`scripts/bench_models.py --realistic` reproduces the per-call numbers on any GPU, and
`scripts/compare_models.py` runs whole assessments per model.

**Alternatives we did not take.** One large prompt that writes the whole report would be simpler, but its numbers and
claims could not be checked one by one, and a 4,096-token window cannot hold the evidence.

## 6. Evidence and interpretation

The system met 4 of its 5 goals on the climbing idea; it missed "no false claims", the goal that matters most for
trust.

**Test 1: a full run against the five goals** (Qwen 2.5 7B, 8 GB MacBook, 45 searches and 16 page reads).

| Goal | Result | Status |
| --- | --- | --- |
| Only relevant sources | 0 of 43 cited sources off topic | Met |
| Every number traces back | every memo number passed the publication gate | Met |
| Clear experiments | 3 experiments, each with pass/fail thresholds | Met |
| Under 30 minutes | 22 minutes, 26 model calls | Met |
| No false claims | 2 evidence levels overstated: competitor pages taken as proof that climbers have the problem | Missed |

**Test 2: how accurate is each check?** We hand-labelled cases from real runs and measured every validation layer
(`eval/validator_benchmark.py`). A false accept lets a bad source or claim through; a false reject throws away a good
one.

| Layer | Cases | Accuracy | False accepts | False rejects |
| --- | --- | --- | --- | --- |
| Relevance gate | 25 | 1.00 | 0 | 0 |
| Source type | 15 | 1.00 | - | - |
| Claim support, code only | 16 | 0.75 | 4 | 0 |
| Claim support, code + model check | 16 | 0.81 | 3 | 0 |
| Claim support, as published | 16 | 0.94 | 1 | 0 |
| Competitor identity | 11 | 0.91 | 0 | 1 |

**Test 3: what the agentic layer changes, on frozen evidence.** Every search result is cached, so two runs of the
same idea read identical web evidence. We ran the climbing idea twice on the same cache with Qwen 2.5 7B: once with
the agentic layer off, once on (14B as second judge).

| | Layer off | Layer on |
| --- | --- | --- |
| Questions answered at least partly | 2 of 12 | 2 of 11 |
| Usable findings (all from independent sources) | 2 | 2 |
| Decisive findings re-read by the judges | - | 2, both changed |
| Verdict | validate first | validate first |
| Model calls / minutes | 25 / 3.5 | 35 / 4.4 |

**Test 4: the judges alone, on the same findings.** To isolate the judges, we ran only the two judges (7B and 14B)
over the findings the layer-off run had already published. Both passed every control item.

| Finding the run counted as support | Judges | Effect |
| --- | --- | --- |
| "Reddit forums are used by climbers to find partners *for outdoor climbing*", counted for "enough indoor climbers in Pittsburgh take part" | stance set to neutral | cold start: supported -> weak (correct) |
| the same finding, counted for "early users are reachable through existing channels" | stance set to neutral | channels: supported -> weak (debatable: Reddit is a channel) |
| "Climbing apps like NIVA and Gora are designed to help find partners, indicating the problem is significant" | both judges accepted it as support | problem stays supported (missed: competitors existing is not customer evidence) |

**Test 5: the judges on hand-labelled claims.** The same 16 labelled claims as Test 2, judged on (claim, passage)
with a control item per batch of four. All controls passed.

| Layer | Accuracy | False accepts | False rejects |
| --- | --- | --- | --- |
| Judge alone, Qwen 2.5 7B | 0.81 | 0 | 3 (over-strict) |
| Judge alone, Qwen 2.5 14B | 0.94 | 1 | 0 |
| Both judges combined | 0.94 | 1 | 0 |
| Published checks + judges | 0.94 | 1 | 0 |

On this benchmark the judges match the existing checks but do not beat them: the one claim every layer wrongly
accepts (a competitor claim whose passage is related but does not state it) gets past the judges too. Their value is
on the stance question that code cannot check at all (Test 4).

**Test 6: model size on frozen evidence.** `scripts/compare_models.py` ran the whole pipeline, agentic layer on,
with Qwen 2.5 7B and 14B on the same cached evidence (14B also as second judge).

| | Qwen 2.5 7B | Qwen 2.5 14B |
| --- | --- | --- |
| Questions answered at least partly | 4 of 12 | 2 of 12 |
| Usable findings (independent) | 4 (4) | 2 (2) |
| Direct competitors kept | ClimbMate | Gora, Climbing Buddy |
| Valid JSON on the first try | 100% | 97% |
| Model calls / tokens / minutes | 32 / 33,949 / 4.9 | 35 / 39,232 / 10.3 |

14B identified the right competitors (both are partner-finding apps) but answered fewer questions and took twice as
long; 7B answered more but, before our competitor fix, also listed a climbing gym. With one run each and the 7B answer
rate varying from 0 to 4 across runs, this does not show that either size is better at answering; it shows 14B is
not a free upgrade on a laptop. The same script runs twelve open models (Llama, Mistral, Gemma, Qwen 3, Phi-4,
Granite, OLMo) on a bigger machine.

**Test 7: demo.** A 63-second screen recording of the app
([presentation/Demo_AI_Startup_CoFounder.mp4](../presentation/Demo_AI_Startup_CoFounder.mp4)): typing the idea; the app
asking who pays and the founder's answer ($5 a month); the research starting; a fast-forward card; then the finished
run of that exact idea (`outputs/qp-on.*`, 4.8 minutes on an Apple M5): the recommendation, questions marked as
written or rewritten by the planner with their sources, the Agent decisions tab (question order, skeptic, judges) and
the experiments, priced at the founder's $5, with the form for recording results.

**Also in the repo.** 121 automated tests run without network or model. A demo harness re-runs four existing
businesses (Airbnb, Duolingo, Zoom, Uber) described generically and checks whether the known competitors are found.

**What this shows about the goal.** The structural goals hold: the founder gets on-topic sources, traceable numbers,
actionable experiments and a run time that fits a laptop. The relevance gate is reliable, and layering checks raises
claim-support accuracy from 0.75 to 0.94. Trust is not yet fully earned: errors that survive are errors of *meaning*,
which keyword checks cannot see. The memo is a sound first pass, but a founder should still open the key sources
before acting.

## 7. Ablation: Qwen 2.5 3B vs 7B

To test the model choice, we ran the same code, settings and idea with the smaller 3B model. 7B was more careful; 3B
was 4.5x faster.

| | 3B | 7B |
| --- | --- | --- |
| Rubric score (9 dimensions, 0-27) | 12 | 20 |
| Partner-finding competitors found | 1 | 6 |
| Claims its sources do not support | 2 | 0 (said "not enough evidence") |
| Experiments with thresholds | 1 | 3 |
| Run time / model calls | 5 min / 25 | 22 min / 26 |

![7B scores higher than 3B on 7 of 9 rubric dimensions](report/ablation.png)

The biggest gap is in actionability: 7B produced three experiments with thresholds where 3B produced one. Feasibility
and business reasoning scored the same; free search returned little on feasibility for either model.

**Caveats.** One run per model, one idea, scored by our own team (0 = wrong or misleading, 3 = specific and
evidenced). The two runs searched the live web 14 minutes apart, so the evidence differed as well as the model. This is
a first look, not proof that 7B is better in general. 7B also had its own errors (section 6).

## 8. Limitation: checks match words, not meaning

A claim can pass every check and still be false. In the 3B run, the report said *"Climbers in Pittsburgh are willing
to pay."* The source it cited was a Reddit post from someone looking for outdoor climbing partners, with nothing about
money.

| Check | Result |
| --- | --- |
| On topic | passed: the post is about finding climbing partners |
| About Pittsburgh | passed: the post is local |
| Cited correctly | passed: the citation points at a real retrieved source |
| Actually about paying? | not checked by meaning |

**Why it happens.** Our checks are lexical: they confirm that words, numbers and places in a claim appear in its
source. They cannot tell whether the source supports what the claim *means*. The model also labels each finding as
supporting or contradicting the idea, and code does not verify that label. The 7B run's two overstated evidence levels
have the same root cause.

**What we do about it.** Two layers now. A rule rejects any claim about paying whose cited text never mentions
money, which blocks this exact case. And the judges re-read every decisive finding for meaning, on the finding, its
passage and the hypothesis. That is a partial fix, not a cure: on frozen evidence they caught one overstated
assumption and missed the one we already knew about (competitors existing read as proof of the customer problem),
because both judges are small models reading the same short text (Test 4). Every memo still links each claim to its
passage, and we tell founders to open the key sources before acting.

**Our own layer hid answers.** Self-consistency kept a finding only if another sample cited the same source *and*
used similar wording. Hotter samples paraphrase, so on the most decisive questions, exactly where sampling runs,
good findings were voted out: in one run, "how do climbers find partners today?" had samples *answered, answered,
insufficient* and lost all three findings. Agreement now needs the same source *or* similar wording, and a test
covers the case. The agentic-layer numbers in Tests 3 and 6 were measured before this fix.

**The model is the noisiest part.** Two 7B runs with identical settings, an hour apart, answered 0 and 2 questions,
and an earlier run answered 3 of 11: the model sometimes demands evidence specific to Pittsburgh and rejects good
general threads. The agentic layer did not raise the answer rate (2 of 12 vs 2 of 11 on frozen evidence); it changes
*which* findings count, at the cost of 10 more calls. Measuring this properly needs several runs per setting.

**Other limitations.** Free search is thin for local questions such as how many climbers live in Pittsburgh; the memo
then gives a counting method instead of a number. Repairs rarely improved a question (0 of 4 in the earlier runs, 0 of 2 in the agentic run).
Economics defaults are labelled rules of thumb. Results come from one idea; a second concept was run only on stub
data.

## 9. Presentation: 14 slides in about 9 minutes 45 seconds, plus 2 backup slides

The talk follows the rubric in order and lands the takeaway before the 10-minute mark, with about 15 seconds to spare.
Each title states the slide's point, so the titles alone tell the story. The deck is
[presentation/Final_Presentation_AI_Startup_CoFounder.pptx](../presentation/Final_Presentation_AI_Startup_CoFounder.pptx);
each slide's speaker notes carry its script and time.

| # | Slide | Rubric part | Time |
| --- | --- | --- | --- |
| 1 | Title | Intro | 0:20 |
| 2 | Founders can't check what a chatbot tells them | Problem and goal | 0:40 |
| 3 | Success: a first pass a founder can trust | Problem and goal | 0:30 |
| 4 | Our solution: a co-founder that shows its work | Problem and goal | 0:30 |
| 5 | Agents propose, code decides (the agent flow) | Agent design: architecture | 1:05 |
| 6 | The model asks, code checks (questions, evidence, checks) | Agent design | 0:45 |
| 7 | One idea, from a sentence to a decision | Agent design: worked example | 0:45 |
| 8 | Demo video (63 seconds) | Evidence: demo | 1:05 |
| 9 | Design choice: an open model, not GPT or Claude | Agent design: one design choice | 0:45 |
| 10 | A run costs $0 and about five minutes (tokens, time, GPU, instances) | Evidence: cost | 0:40 |
| 11 | 4 of 5 goals met, and the miss matters most | Evidence: test and interpretation | 0:40 |
| 12 | The agents change which evidence counts (two experiments on frozen evidence) | Evidence: tests | 0:55 |
| 13 | How a false claim still gets through | Evidence: one limitation | 0:40 |
| 14 | Takeaway and questions | Close | 0:25 |
| B1 | Backup: one model server, many roles | Questions | - |
| B2 | Backup: business types and financial sources | Questions | - |

**Main takeaway.** One line in; a sourced, checked decision memo out, in about five minutes, free, on a laptop.
Agents propose, code decides, and the agents argue with each other before anything reaches the founder. The remaining
weakness is meaning, not structure.

## 10. Anticipated questions

Short, direct answers drawn from the project, with the uncertainty stated where it exists.

**How is this different from asking ChatGPT with web search?** Every claim links to the passage it rests on, and code
rejects findings their source doesn't back. Numbers, the verdict and the experiments are computed, not generated. It
also runs free and locally on an open model.

**How do you know the recommendation is right?** We don't, in general: there is no ground truth for an untested idea.
We check that each step is sound (sources, numbers, experiments) and measured the checks on hand-labelled cases. The
verdict is conditional, and the experiments exist to find out.

**Isn't "validate first" a safe default?** It is the honest answer when the decisive assumptions lack evidence, which
is common for an idea with no users. *Proceed* requires independent support for the problem, switching and payment.
The memo also says exactly what would flip the verdict.

**Why not just use GPT or Claude?** Not cost: a run is about 21,000 tokens, which is cents. Three reasons: the
founder's unlaunched idea never goes to a model provider; open weights don't change, so our measurements stay valid;
and the model's narrow job didn't need more (19 of 19 calls returned valid JSON on the first try). The honest cost is
reading meaning, which is our main failure. A hosted model is a two-setting change, and comparing it on frozen
evidence is the next experiment.

**Is 7B really better than 3B?** On our one comparison, yes: 20 vs 12 of 27, and no unsupported claims. But it is one
run per model, scored by us, with live searches 14 minutes apart. A fair test would freeze the evidence and run each
model three times with a blind second rater.

**Is this really an agent, or a pipeline?** Both, on purpose. The orchestrator fixes the stage order, and inside it
nine model roles make the judgements code cannot: what a page says, which names are competitors, whether an answer
fits its question. One loop is open-ended: the research planner chooses its next search or page to read, within
budgets and a validator. Autonomy sits where a small model is reliable, and code keeps control everywhere a mistake
would reach the founder unchecked.

**Is it one LLM or many? Who orchestrates?** One model server and, by default, one loaded model (Qwen 2.5 7B) serve
all twelve roles; a role is a prompt with its own schema, not a separate process. The orchestrator is our own Python
(`pipeline.py`): it fixes the stage order, runs every tool, enforces budgets and checkpoints each stage, while the
code decision planner picks the next question. Optional second instances: a 14B model as second judge and an
escalation model, loaded side by side.

**Why not Grok?** The open Grok-1 has 314 billion parameters, far beyond a laptop or a single lab GPU; newer Grok
models are hosted APIs, which falls under the same trade-off as GPT or Claude (section 5). Any OpenAI-compatible
endpoint works by changing two settings, so it could be compared on frozen evidence like our 3B, 7B and 14B runs.

**Does it treat every business the same?** No. Code classifies how the idea makes money from the founder's words
(consumer app, B2B subscription, marketplace, services, hardware). Each type adds its own research queries (take rate
for a marketplace, bill of materials for hardware, hourly rates for services) and its own caveats on the economics,
and three cost scenarios (solo founder, part-time team, venture-backed team) cover the organisational split.

**Where do private-company financials come from?** Private startups publish no accounts, so the cost question
searches Crunchbase (funding, headcount hints), Glassdoor (salaries for team costs), news funding announcements and
SEC EDGAR for public comparables. Both Crunchbase and Glassdoor keep most detail behind a login, so we use only what
search results and public pages show, labelled as estimates. In our live runs, Glassdoor's public salary page gave a usable team-cost figure (software engineer, $123,410 a year plus
$30,548 additional pay), and Crunchbase News gave a comparable seed round ($3.9 million for a social app), kept as an
estimate.

**Why not LangChain or LangGraph?** The workflow is a fixed sequence with bounded loops, so plain Python was simpler to
test and checkpoint. Every model action is validated by code before it runs. A framework would add little and hide the
control flow.

**How do you stop invented or wrong competitors?** A name must appear in retrieved evidence, and sources must show it
with the product category. A business that only shares a name, like a hotel called KAYA, is marked irrelevant.
Identity checks scored 0.91 on our labelled cases, with no false accepts.

**What about prompt injection from web pages?** Retrieved text is framed as untrusted data and instruction-like
phrases are stripped. The model can only propose a search or a fetch of a result it was shown; code validates both and
executes nothing else.

**How would you fix the meaning problem?** One short verification call per decisive finding: quote plus supports,
contradicts or irrelevant. That adds about six calls per run. We have not built it, and a 3B fact-checker already
showed false accepts on our cases, so a 7B check would need measuring first.

**Does it generalise beyond climbing?** Not yet shown. A harness re-runs four existing businesses (Airbnb, Duolingo,
Zoom, Uber), and a second concept ran on stub data only. The questions are built from the idea's brief, not from
climbing-specific code, but live results on other ideas are the next measurement.

**Are the economics realistic?** They are deliberately lean and labelled. With no price evidence the $8/month price is
a placeholder, and the 4% paying share and costs are rules of thumb. The memo flags this, and the experiments are
designed to replace them with real numbers.

**Why does a run take 20 minutes?** About 26 sequential calls to a 7B model on a laptop, plus searches and page reads.
The 3B model takes 5 minutes; a GPU or hosted server would cut both. Runs are checkpointed, so an interruption
resumes.

**What does it cost?** Nothing: an open model through Ollama and keyless search. A Brave API key or SearXNG instance
makes search more reliable but is optional.

## Appendix: reproduce it

Code: [github.com/srivathsanb14/ai-startup-cofounder](https://github.com/srivathsanb14/ai-startup-cofounder).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
scripts/setup_ollama.sh --model qwen2.5:7b-instruct
streamlit run app.py
```

The command line is `python -m startup_cofounder "your idea"`; `pytest -q` runs the 121 tests and
`python eval/validator_benchmark.py` the check benchmark.

| Path | Contents |
| --- | --- |
| `startup_cofounder/` | The workflow: orchestrator, agents, checks, economics, report |
| `app.py` | Streamlit app |
| `tests/` | 121 tests, no network or model |
| `eval/` | Validator benchmark, demo cases on existing businesses, gold labels |
| `outputs/` | Example run of the climbing idea: memo, evidence appendix and full JSON |
| `docs/` | DESIGN, CONFIGURATION, EVALUATION, this report |
| `presentation/` | Slides, demo video and this report as a Word document |
