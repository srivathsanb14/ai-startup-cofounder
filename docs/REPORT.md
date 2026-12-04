# AI Startup Co-Founder: Project Report

*AI Agents for Engineers, Fall 2026, project #39. Team Agents of Chaos: Owen Liston, Jacob Barry,
Srivathsan Badrinarayanan, Jimmy Wang. A Word copy is in
[presentation/](../presentation/Final_Project_Report_AI_Startup_CoFounder.docx).*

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
(what a finding must mention, which sources count, whether it must be local). Each assumption comes with a draft
question (for example "Why have similar products failed?") that tells the planner what the memo needs; the planner
rewrites every draft for the idea. The draft text is used only if the model fails outright.

The planner rarely says which draft it improves, and often writes two-part questions. Code therefore matches every
question to its closest draft for the same assumption and trims a tacked-on second part (*"..., and what are their
drawbacks?"*). A 7B model also writes one question per assumption and skips drafts it is not pointed at, such as
"why did similar products fail?", which in an earlier run kept its draft text. Each skipped draft therefore gets its
own short call, *"rewrite this one question for this idea"*, checked by the same rules. In the case-study run the
planner wrote all 13 questions (5 planner calls). Getting there took fixes we found by measuring: the planner's first searches
were full sentences, rewritten questions grew the search budget, and the self-consistency vote erased good answers
(section 8). With those fixed, on frozen evidence, the planner-off run answered 1 of 12 questions and the planner-on run
2 of 12; one run each, so a first look.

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

**Web search: who does it, and how.** No agent touches the web. The planners only *propose* queries; code checks
each one and runs it, and agents only ever see results code hands them.

1. *Queries.* Each research question carries its own short keyword searches (the planner's, checked by code), one
   search deliberately aimed at evidence *against* its assumption, and fallbacks. The competitor stage adds fixed
   searches, follow-ups on each name (`"<name>" app`, `<name> pricing`, `<name> reviews`) and up to two
   research-planner proposals. The skeptic gets its own small budget of counter-searches.
2. *Engines.* `web_search` uses Brave if `BRAVE_API_KEY` is set, SearXNG if `SEARXNG_URL` is set, and otherwise
   DuckDuckGo, which needs no key. `news_search` (Google News RSS), `wikipedia` and `hn_search` (Hacker News) add
   other kinds of source. Searches run in four parallel threads, every result is cached for 24 hours so runs can be
   repeated (`CACHE_TTL_HOURS` freezes the cache), and a failing tool returns an error result instead of crashing.
3. *Relevance gate.* Every result is scored against the coordinator's research frame; off-topic results are kept in
   the trace but never reach a model.
4. *Page reader.* The best page for a question is fetched and split into passages, ranked by BM25 against the
   question.
5. *Evidence store.* Every result and passage gets an id. An analyst sees at most six, no more than two from one
   website, and can cite only those.

Budgets are 45 searches and 16 page reads per run; section 4 shows how one run used them.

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

## 4. Case study: one idea from input to decision

The worked example of the talk (`outputs/case-study.*`): one live run with Qwen 2.5 7B and 14B as second judge,
4.4 minutes and 43 model calls on an Apple M5. The demo video shows this same run in the app.

1. **Input.** *"A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based
   on gym, availability, experience and discipline."* The app noticed the founder had not said who pays and asked;
   the answer, *climbers, $5 a month*, was added in the founder's words.
2. **Assumptions (model + code).** The brief agent restated the idea; code built nine assumptions and scored how much
   each could change the verdict: the problem being real 1.00 (it can decide the verdict on its own), paying 0.25,
   market size 0.25, switching 0.125.
3. **Competitors (model + search).** The research planner proposed one extra search (*"indoor climbing apps features
   pricing user base"*), which code checked and ran. MyClimb (which lets users find climbing partners) and Grimpar were
   kept as direct competitors, Facebook groups and forums as a free substitute. The fact-checker failed its hidden
   control item, so its verdicts on competitor claims were set aside and only the code checks applied.
4. **Questions (model, checked by code).** The planner wrote all 13 questions, for example *"How often do adult
   indoor climbers in Pittsburgh experience the need to find compatible climbing partners?"* and *"Why have similar
   climbing partner apps failed or shut down?"*. Code asked the problem question first.
5. **Evidence (models, checked by code).** Most questions found no source that answered them, and the memo says so
   instead of guessing: how often climbers struggle, whether they would pay, how many there are. The one usable
   source, a Pittsburgh climbing Facebook page, says *"many climbers post looking for buddies at Ascend"* and that
   groups host meetups; the skeptic read the same page as climbers already managing with free groups. The two judges
   re-read the decisive finding (Facebook and Meetup groups as channels), agreed the page says it, but ruled it
   unrelated to the assumption, so it no longer counts as support.
   *How the search went:* code ran 43 of its 45 searches and read 15 of 16 pages, collecting 305 results: 116 on
   topic, 58 weak, and 131 off-topic results dropped before any model saw them. The memo cites 2 sources.
6. **Economics (code).** At the founder's $5 a month, a solo founder with $150 of monthly costs needs 86 paying users
   (about 2,100 active at a 4% paying share) and $3,300 to reach the next milestone.
7. **Decision (code).** *Test before building*: independent evidence does not yet show that the problem is real,
   that people would switch, that enough use it in one place, or that they would pay.
   Proceed if the first tests hit their pass lines; change the plan if people use it but won't pay; stop if few take
   part even when it is run by hand.
8. **Action (code).** First, problem interviews: 12-15 climbers about the last time they looked for a partner
   ($0-150, 1-2 weeks; pass if 6 of 12 describe a recent case). Then run partner matching by hand at one gym for four
   weeks ($100-300) and build the app only if 30+ climbers take part each week, half of requests find a partner and
   30% come back in week 3.

One honest catch from this run: the report says *"Grimpar, MyClimb already address the same need"*. MyClimb's source
says it finds partners; Grimpar's describes routes and gym updates. The words matched, so the code checks passed it,
and the fact-checker, which reads meaning, had been set aside for failing its control item. This is the meaning
problem of section 8.

## 5. Design choice: research that runs on your own laptop

The whole research assistant runs on the founder's own device: every agent, every check and the memo, on an open
model (Qwen 2.5 7B Instruct through Ollama). The idea, the evidence packets and every model answer stay on the
laptop; the only thing that leaves it is short web searches. No model provider sees or stores what the founder is
working on, and there is no account, API key or bill. A small local model can do this job for the reasons below.

| Reason | What it means here | Evidence from this project |
| --- | --- | --- |
| Nothing goes to a third party | The founder's idea and the model's reading of the evidence never leave the device; only search queries do | The model server is `localhost:11434`; the only outbound traffic is search queries and downloads of public pages |
| The job is narrow | Each model call answers one question from at most six snippets and fills in a short form. Code does the reasoning, the arithmetic and the verdict, so the model never needs frontier-level reasoning | Every 7B call in our recorded runs returned valid JSON on the first try; the case study used 36 calls of this kind |
| Bigger wasn't better here | A larger model is slower on a laptop and, on our tests, not clearly better at this job | On the same cached evidence, 14B answered 2 of 12 questions in 10.3 minutes against 7B's 4 of 12 in 4.9; 3B accepted two claims its sources did not support (12 vs 20 of 27 on our rubric) |
| Evidence is the limit | The questions that matter most, whether people will pay and how many customers there are, are rarely answered by free web search. A smarter reader cannot read evidence that is not there | In the case study, no source answered either question; the memo turns them into experiments |
| Same model, same results | Open weights are a file that does not change, so our measurements stay valid. Hosted models are updated and retired without notice | Ollama model ID `845dbda0ea48`; our benchmark and saved-run regression tests stay meaningful |
| It was our brief | The project proposal committed to "open-source LLMs (Llama/Qwen) with a small tool library" and free tools | README, course deliverables |
| No lock-in | A hosted model is a two-setting change (`LLM_BASE_URL`, `LLM_MODEL`), and every check still runs | `llm.OpenAICompatLLM` |

Cost is not the argument: a run uses 20,000-40,000 tokens, which costs cents on an API. The argument is that the
research happens on the founder's own device, and a small model is enough to do it there.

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

In the case study the system met four of its five goals and partly met the fifth, no false claims. An earlier full
run on an older laptop shows the same pattern.

**The case study against the five goals** (the run of section 4, Apple M5):

| Goal | Result | Status |
| --- | --- | --- |
| Only relevant sources | 0 of 2 cited sources off topic; 131 off-topic results dropped before any model saw them | Met |
| Every number traces back | all 65 numbers found in the validated data | Met |
| Clear experiments | 3, each with a pass/fail target | Met |
| Under 30 minutes | 4.4 minutes | Met |
| No false claims | 1 competitor described beyond its source (section 8) | Partly |

**Test 1: an earlier full run against the five goals** (Qwen 2.5 7B, 8 GB MacBook, 45 searches and 16 page reads).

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

**Test 7: demo.** A 66-second screen recording of the case-study run in the app
([presentation/Demo_AI_Startup_CoFounder.mp4](../presentation/Demo_AI_Startup_CoFounder.mp4)): typing the idea; the app
asking who pays and the founder's answer ($5 a month); the research starting; a fast-forward card; then the finished
run of that exact idea (`outputs/case-study.*`, 4.4 minutes on an Apple M5): the recommendation, questions marked as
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

**The same failure in the case study.** The report said *"Grimpar, MyClimb already address the same need."* MyClimb
does; Grimpar's source describes creating routes, gym updates and events, not finding partners. The words (climbers,
indoor climbing gyms, connect) match the source, so the lexical checks passed it. The fact-checker, the one step that
reads meaning for competitor claims, failed its hidden control item in this run, so its verdicts were set aside as
designed. Every claim links to its source, so a founder can catch this; our checks cannot yet.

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

## 9. Presentation: 14 slides in about 9 minutes 35 seconds, plus 6 backup slides

The talk follows the rubric: the problem and goal, with the running example (the climbing-partner app) introduced
alongside the solution; how the system works, what each part does and how the web search works; the design choice;
the case study in three steps (the questions the planner wrote, how the agents researched them, what it found and
recommends); the demo of the same run; how that run scored against our goals and where it slips; and what we learned.
Case-study numbers appear only once the case study has been introduced. The deck is
[presentation/Final_Presentation_AI_Startup_CoFounder.pptx](../presentation/Final_Presentation_AI_Startup_CoFounder.pptx);
each slide's speaker notes carry its script and time.

| # | Slide | Rubric part | Time |
| --- | --- | --- | --- |
| 1 | Title | Intro | 0:20 |
| 2 | Founders can't check what a chatbot tells them | Problem and goal | 0:35 |
| 3 | What success looks like (five goals) | Problem and goal | 0:25 |
| 4 | Our solution, and the running example | Problem and goal | 0:30 |
| 5 | Agents propose, code decides (the architecture) | Agent design | 1:00 |
| 6 | What each part does | Agent design | 0:45 |
| 7 | How the web search works | Agent design | 0:35 |
| 8 | Design choice: research that runs on your own laptop | Agent design: one design choice | 0:45 |
| 9 | Case study 1: the questions the planner wrote, in the order asked | Agent design: worked example | 0:40 |
| 10 | Case study 2: how the agents researched it (searches to cited sources; model calls) | Agent design: worked example | 0:40 |
| 11 | Case study 3: what it found, what it recommends | Agent design: worked example | 0:45 |
| 12 | Demo: the same run in the app (66 s) | Evidence: demo | 1:10 |
| 13 | Results: how the case study measured up, and where it slips | Evidence: test, interpretation, limitation | 0:45 |
| 14 | What we learned | Close | 0:40 |

Backups, titled by the question they answer: one model or many; what a run costs; would a bigger model help; other
kinds of business and financial sources; how each finding is checked; do the agents actually help.

**What we learned.** Small models work if the questions are small. Evidence, not the model, is the bottleneck, so
the honest output is a cheap test. Measure your own safeguards: our agreement vote was quietly deleting good answers
until we measured it. And matching words isn't understanding: the checks catch missing sources and wrong numbers, not
a claim that reads its source wrong.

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

**Why not just use GPT or Claude?** Because the research runs on the founder's own laptop: the idea and every model
answer stay on the device, and only short searches go out. A small model is enough for that: each call is a narrow
form-filling task while code does the reasoning, and in our test the 14B model answered fewer questions and took
twice as long. Open weights also keep our results repeatable, and open models were our brief. Anyone who prefers GPT
or Claude can switch with two settings; every check still runs.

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

The command line is `python -m startup_cofounder "your idea"`; `pytest -q` runs the 123 tests and
`python eval/validator_benchmark.py` the check benchmark.

| Path | Contents |
| --- | --- |
| `startup_cofounder/` | The workflow: orchestrator, agents, checks, economics, report |
| `app.py` | Streamlit app |
| `tests/` | 123 tests, no network or model |
| `eval/` | Validator benchmark, demo cases on existing businesses, gold labels |
| `outputs/` | Example run of the climbing idea: memo, evidence appendix and full JSON |
| `docs/` | DESIGN, CONFIGURATION, EVALUATION, this report |
| `presentation/` | Slides, demo video and this report as a Word document |
