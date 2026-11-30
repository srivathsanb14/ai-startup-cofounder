# AI Startup Co-Founder: Project Report

*AI Agents for Engineers, Fall 2026, project #39. Team Agents of Chaos: Owen Liston, Jacob Barry,
Srivathsan Badrinarayanan, Jimmy Wang. A Word copy is in
[presentation/](../presentation/Project_Report_AI_Startup_CoFounder.docx).*

## Summary

AI Startup Co-Founder turns a one-line business idea into a 2-4 page decision memo in about 20 minutes, free, on an
8 GB laptop. Every claim links to the passage it rests on, and code computes every number, the verdict and the
experiments.

On our worked example, a climbing-partner app in Pittsburgh, the system met 4 of our 5 success goals with Qwen 2.5 7B.
It missed the most important one: two evidence levels in the report were overstated. An ablation with Qwen 2.5 3B on
the same code ran 4.5x faster but scored 12/27 against 7B's 20/27 on our rubric.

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

## 3. Agent design: one idea from input to decision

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
5. **Check the evidence (code).** Findings that fail any check are dropped or marked (section 5). The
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

## 4. Design choice: a small, local model with small calls

We run Qwen 2.5 7B Instruct locally through Ollama and keep every model call small; code owns everything else.

**Why this model.**

| Reason | Detail |
| --- | --- |
| Open and free | Open weights; no API bill for a founder, and the model runs on their own machine |
| Fits a student laptop | About 5 GB of memory on an 8 GB MacBook; the 14B version needs more than 8 GB |
| Reliable structured output | Fills our JSON schemas consistently, which our checks depend on |
| Free tools around it | DuckDuckGo search, Google News RSS, Wikipedia and Hacker News; no keys needed |

**What the choice forces.** A 7B model with a 4,096-token context handles one narrow task well and loses track of
large ones. So each call answers one question, sees at most 6 pieces of evidence (at most 2 from any one website), and
returns a short JSON answer (about 450 tokens for an analyst). Temperature is 0.2. Code does all arithmetic, so the
numbers in the memo always add up.

**Trade-off.** Code can check words, numbers and places, but not meaning. A finding that reuses the right words while
misreading its source can pass (section 7).

**Alternatives we did not take.** One large prompt that writes the whole report would be simpler, but its numbers and
claims could not be checked one by one, and a 4,096-token window cannot hold the evidence. A hosted model would read
better, but costs money per run and sends the founder's idea to a third party. We tested the size choice directly with
an ablation (section 6).

## 5. Evidence and interpretation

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

**Test 3: demo.** A 60-second screen recording of the app
([presentation/Demo_AI_Startup_CoFounder.mp4](../presentation/Demo_AI_Startup_CoFounder.mp4)): typing the idea, the
run starting, then the finished report with its recommendation, every question with links to its sources, and the
experiments. The 20-minute run is skipped; the report shown is a saved run of the same idea, included in
[outputs/](../outputs/).

**Also in the repo.** 98 automated tests run without network or model. A demo harness re-runs four existing
businesses (Airbnb, Duolingo, Zoom, Uber) described generically and checks whether the known competitors are found.

**What this shows about the goal.** The structural goals hold: the founder gets on-topic sources, traceable numbers,
actionable experiments and a run time that fits a laptop. The relevance gate is reliable, and layering checks raises
claim-support accuracy from 0.75 to 0.94. Trust is not yet fully earned: errors that survive are errors of *meaning*,
which keyword checks cannot see. The memo is a sound first pass, but a founder should still open the key sources
before acting.

## 6. Ablation: Qwen 2.5 3B vs 7B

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
a first look, not proof that 7B is better in general. 7B also had its own errors (section 5).

## 7. Limitation: checks match words, not meaning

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

**What we do about it.** A rule now rejects any claim about paying whose cited text never mentions money, which
blocks this exact case. It is one keyword rule, not a general fix. Every memo therefore links each claim to its
passage, and we tell founders to open the key sources before acting.

**Other limitations.** Free search is thin for local questions such as how many climbers live in Pittsburgh; the memo
then gives a counting method instead of a number. Repairs rarely improved a question (0 of 4 in the measured runs).
Economics defaults are labelled rules of thumb. Results come from one idea; a second concept was run only on stub
data.

## 8. Presentation: 13 slides in about 9 minutes 35 seconds

The talk follows the rubric in order and lands the takeaway before the 10-minute mark, with about 25 seconds to spare.
The deck is [presentation/Final_Presentation_AI_Startup_CoFounder.pptx](../presentation/Final_Presentation_AI_Startup_CoFounder.pptx);
each slide's speaker notes carry its script and time.

| # | Slide | Rubric part | Time |
| --- | --- | --- | --- |
| 1 | Title | Intro | 0:20 |
| 2 | The problem, and who it's for | Problem and goal | 0:45 |
| 3 | What success looks like (five goals) | Problem and goal | 0:30 |
| 4 | Our solution | Problem and goal | 0:35 |
| 5 | How it works (five steps) | Agent design | 0:55 |
| 6 | Inside steps 3 and 4: the 11 questions and the checks | Agent design | 1:00 |
| 7 | Following one idea, input to decision | Agent design: worked example | 1:00 |
| 8 | Demo video | Evidence: demo | 1:00 |
| 9 | Design choice: a small, local model | Agent design: one design choice | 0:50 |
| 10 | Did it meet our goals? | Evidence: test and interpretation | 0:50 |
| 11 | Ablation: 3B vs 7B | Evidence: test | 0:40 |
| 12 | How a false claim got through | Evidence: one limitation | 0:45 |
| 13 | Takeaway and questions | Close | 0:25 |

**Main takeaway.** One line in; a sourced, checked decision memo out, in about 20 minutes, free, on a laptop. Its
weakness is meaning, not structure.

## 9. Anticipated questions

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

**Is 7B really better than 3B?** On our one comparison, yes: 20 vs 12 of 27, and no unsupported claims. But it is one
run per model, scored by us, with live searches 14 minutes apart. A fair test would freeze the evidence and run each
model three times with a blind second rater.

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

The command line is `python -m startup_cofounder "your idea"`; `pytest -q` runs the 98 tests and
`python eval/validator_benchmark.py` the check benchmark.

| Path | Contents |
| --- | --- |
| `startup_cofounder/` | The workflow: orchestrator, agents, checks, economics, report |
| `app.py` | Streamlit app |
| `tests/` | 98 tests, no network or model |
| `eval/` | Validator benchmark, demo cases on existing businesses, gold labels |
| `outputs/` | Example run of the climbing idea: memo, evidence appendix and full JSON |
| `docs/` | DESIGN, CONFIGURATION, EVALUATION, this report |
| `presentation/` | Slides, demo video and this report as a Word document |
