# Presenter guide: AI Startup Co-Founder

Everything needed to give the final presentation: files, who says what, the full script with timings, the demo, likely questions and a day-of checklist. The script below is generated from the deck's speaker notes, so the two always match.

## 1. Files

| File | Use |
| --- | --- |
| `Final_Presentation_AI_Startup_CoFounder.pptx` | The deck; the demo video is embedded on slide 8, speaker notes on every slide |
| `Final_Presentation_AI_Startup_CoFounder.pdf` | Backup if PowerPoint or Keynote is not available (no video) |
| `Demo_AI_Startup_CoFounder.mp4` | The demo on its own, in case the embedded video does not play |
| `Project_Report_AI_Startup_CoFounder.docx` | The written report; also `docs/REPORT.md` |
| `PRESENTER_GUIDE.md` | This guide |

Nothing needs a network connection: the video is embedded, and the live app (section 5) runs on a laptop.

## 2. Timing and speakers

14 timed slides, 9:25 in total, under the 10-minute limit with about 35 seconds to spare. Two backup slides follow the close for questions.

| Speaker (suggested) | Slides | Time | Ends at |
| --- | --- | --- | --- |
| Owen Liston | 1-4 | 1:45 | 1:45 |
| Jacob Barry | 5-7 | 2:25 | 4:10 |
| Srivathsan Badrinarayanan | 8-11 | 3:05 | 7:15 |
| Jimmy Wang | 12-14 | 2:10 | 9:25 |

Checkpoints for rehearsal: the demo starts at about 6:10; the last slide starts by 8:45. If you are more than 20 seconds behind at the demo, shorten slide 6 to its left panel and slide 9 to its four headlines.

## 3. Script, slide by slide

### 1. AI Startup Co-Founder  (0:20, at 0:00, Owen Liston)

Hi, we're Agents of Chaos. Our project is the AI Startup Co-Founder: give it a one-line business idea and it gives back a short report you can actually check. We'll use one real idea throughout, a climbing-partner app in Pittsburgh.

### 2. Founders can't check what a chatbot tells them  (0:35, at 0:20, Owen Liston)

Who is this for? First-time founders: people with an idea, no business training, and maybe a month to decide whether it's worth it. Today they piece research together from forums, app stores and company websites. They don't know which assumption could sink the idea. And if they ask a chatbot, they get a confident answer they can't check.

### 3. What success looks like  (0:25, at 0:55, Owen Liston)

What does success look like? We set five goals and check them on every report: only relevant sources, every number traceable, no false claims, experiments with a clear pass or fail line, and a run under 30 minutes on a laptop. If all five hold, a founder can trust the first pass enough to act on it.

### 4. Our solution: a co-founder that shows its work  (0:25, at 1:20, Owen Liston)

Our solution is a co-founder that shows its work. You type one line and get back a two-to-four page decision memo. In between, it researches like an analyst, checks every finding against its source, and ends with a decision and a cheap first experiment. It's free: an open model on your laptop and free web search.

### 5. Agents propose, code decides  (1:00, at 1:45, Jacob Barry)

Here's how it works. The top bar is our orchestrator, plain Python. White boxes are AI agents, each one small model call with one job. Grey boxes are our own code with fixed rules. Orange is the founder. Left to right: the idea, plus a clarifying answer or two, becomes a list of assumptions. Agents find competitors, and a name only counts if the evidence shows it. Then a planner agent writes the research questions, and our code picks which one to ask next: always the one that could still change the verdict. In the last stage the system argues with itself. A skeptic looks for evidence against the idea, and two judge models re-read every claim that matters. Code then works out the numbers, the verdict and the experiments. When the founder runs an experiment, the result comes back in and the verdict updates.

### 6. How each question is answered  (0:40, at 2:45, Jacob Barry)

Zooming into one question. On the left, how the evidence is found: code runs the question's searches, including one that looks for evidence against the idea, reads the best page, and picks up to six pieces of evidence, no more than two from one website. Then one analyst call answers, and every finding has to point to the evidence it came from. On the right, what every finding must pass before it reaches the memo. A claim about paying, for example, has to cite text that actually mentions money.

### 7. Design choice: the smallest model that does the job  (0:45, at 3:25, Jacob Barry)

Our main design choice was to use the smallest model that does the job, not GPT or Claude. Four reasons. First, the job is narrow: each call reads a few snippets and fills in a form, and our code does the reasoning and the math. Second, bigger wasn't better here: in our test the 14B model answered fewer questions and took twice as long, and the 3B model accepted false claims, so 7B is the balance. Third, the real limit is evidence: free search rarely says whether people will pay, and a smarter model can't read evidence that isn't there. Fourth, open weights don't change, so our results are repeatable. If someone wants GPT or Claude, it's two settings, and every check still runs. What we give up is reading meaning, and you'll see that in the case study.

### 8. Case study: a climbing-partner app  (0:40, at 4:10, Srivathsan Badrinarayanan)

Let's follow one idea through the system: a social app that helps adult indoor climbers in Pittsburgh find climbing partners. The app first asked who pays, and the founder said climbers, five dollars a month. For this idea to work, four things must be true: climbers struggle to find partners, they'd pay five dollars, there are enough of them in Pittsburgh, and they'd switch from Reddit and Meetup. The system ranks these by how much each could change its recommendation. The first one matters most: if climbers don't struggle, nothing else matters. So it was researched first. The planner model then wrote twelve of the thirteen research questions, like this one.

### 9. Case study: what the research found  (0:40, at 4:50, Srivathsan Badrinarayanan)

What did the research find? First, climbers do struggle to find partners: on Reddit they talk about needing a deep bench of possible partners. Second, free options already exist: Grimpar, MyClimb, and Mountain Project's partner finder, and MyClimb's premium tier costs the same five dollars. Third, two things it could not find: whether climbers would pay, and how many climbers there are in Pittsburgh. It says so rather than guessing. And the skeptic agent added the other side: many climbers find partners through friends and classes, not apps.

### 10. Case study: the recommendation  (0:40, at 5:30, Srivathsan Badrinarayanan)

So the recommendation is: test before building. The need is there, but nothing shows yet that climbers would switch, show up at the same gym at the same time, or pay. The numbers come from our code: at five dollars a month, 86 paying climbers cover a lean 150 dollars of monthly costs. And the next step is cheap: match climbers by hand at one gym for four weeks, and build the app only if at least 30 climbers a week take part, half find a partner, and 30 percent come back.

### 11. Demo: the same idea in the app  (1:05, at 6:10, Srivathsan Badrinarayanan)

DEMO: click the video once; it runs 63 seconds with no sound, so talk over it. This is the same run you just saw, in the app. 0:00: we type the idea, and the app asks who pays; we answer climbers, five dollars a month. 0:14: we press Research and skip ahead past the five-minute run. 0:19: the recommendation, validate first, which means test before building, with the break-even of 86 paying users and the first experiment. 0:26: the research questions, each marked as written by the planner, with links to the sources behind it. 0:36: Agent decisions: the order the questions were asked, the skeptic's counterpoints, and the two judges passing their control item. 0:51: the experiments, priced at the founder's five dollars, and the form where the founder records a result.

### 12. Results: how the case study measured up  (0:45, at 7:15, Jimmy Wang)

How did that run do against our five goals? None of its 16 cited sources was off topic. All 65 numbers in the report trace back to the data. It produced three experiments, each with a target. And it ran in five and a half minutes on a laptop. The fifth goal, no false claims, is only partly met. Two claims say more than their source. Here's one: the report took Mountain Project's partner finder having many users as evidence of demand for a new app. That's a competitor existing, not proof that climbers want this. The words match the source, so our checks passed it, and both judges agreed. Every claim links to its source, so a founder can catch this, but our checks can't yet.

### 13. What each agent did in the case study  (0:45, at 8:00, Jimmy Wang)

Here's what each agent actually did in that run. The question planner wrote twelve of the thirteen questions in the idea's own words. Our decision planner asked the most important question first: do climbers struggle to find partners? The skeptic found the other side, that many climbers find partners through friends and classes. The two judges re-read the two claims behind the recommendation and agreed with both, which also means they missed the claim on the last slide. And the fact-checker passed its hidden test, so its checks counted. In short, the agents change what gets asked and which evidence counts, but they can't create evidence that free search doesn't find.

### 14. WHAT WE LEARNED  (0:40, at 8:45, Jimmy Wang)

What did we learn? First, small models work if the questions are small: split the work into narrow calls and let code do the reasoning. Second, evidence is the bottleneck, not the model: free search rarely answers whether people will pay, so the honest output is a cheap test. Third, measure your own safeguards: our agreement vote was quietly deleting good answers until we measured it. And fourth, matching words isn't understanding: our checks catch missing sources and wrong numbers, but not a claim that reads its source wrong. Thank you, we're happy to take questions.

### Backup: one model server, many roles  (backup, only if asked)

(no notes)

### Backup: what a run costs  (backup, only if asked)

Backup, if asked. What does a run cost? One agentic run of the climbing idea: 35 model calls, about forty thousand tokens, under five minutes on a current laptop GPU, and zero dollars. Per call, the 7B model reads about 580 tokens a second and writes 27; the 14B model is half as fast and needs twice the memory, so a full 14B run took ten minutes. It is one model server: all twelve roles are prompts to the same 7B weights, one call at a time on one GPU, while searches run in parallel. The 14B model is optional, as a second judge. Grok-1 has 314 billion parameters and needs a multi-GPU server; newer Grok is API-only.

### Backup: does a bigger model help?  (backup, only if asked)

(no notes)

### Backup: business types and financial sources  (backup, only if asked)

(no notes)

## 4. The demo (slide 11)

Click the video once to play; it runs 1:05 and has no sound, so talk over it using the chapter list on the slide. If it does not play, open `Demo_AI_Startup_CoFounder.mp4` directly, or show the live app (section 5).

What it shows, in order: typing the idea; the app asking who pays and the answer; the live research log (question planner, decision values); a fast-forward card; the finished report with the recommendation; research questions marked as written or rewritten by the planner, with their sources; the Agent decisions tab (question order, skeptic, judges); the Experiments tab and the form where the founder records a result.

## 5. Running the app live (backup or if asked)

```bash
ollama serve                       # if Ollama is not already running
streamlit run app.py
```

Open a saved report from the sidebar (the climbing idea) instead of starting a new run: a run takes about five minutes on an Apple M5 and longer on older laptops. `python -m startup_cofounder "idea" --mock --offline` shows the report structure in seconds without a model.

## 6. Likely questions

Short answers; the report's section 10 has more. Backups: 1 model server, 2 run cost, 3 model size, 4 business types.

| Question | Answer | Where |
| --- | --- | --- |
| Is this really an agent, or a pipeline? | Both by design: code fixes the stage order; inside it twelve model roles make the judgements code cannot, and three loops are open-ended (research planner, decision planner, repairs), all bounded and validated | slide 5 |
| One LLM or many? Who orchestrates? | One Ollama server, one 7B model serving all twelve roles (roles are prompts); our own Python orchestrator; optional 14B second judge loaded alongside | backup 1 |
| How many tokens, how long, what GPU? | About 35 calls and 40k tokens per run; under 5 minutes on an Apple M5 GPU (7.6 s per 7B call, 12.8 s per 14B call); 22 minutes on an older 8 GB laptop; $0 | backup 2 |
| Why not GPT, Claude or Grok? | The smallest model that does the job: each call is narrow and code does the reasoning; 14B answered fewer questions in twice the time; free search, not the model, limits the evidence; fixed weights keep results repeatable; Grok-1 is 314B, newer Grok is API-only; a hosted model is two settings | slide 7 |
| Which other open models did you try? | Qwen 2.5 3B, 7B and 14B; `scripts/compare_models.py` runs twelve (Llama, Mistral, Gemma, Qwen 3, Phi-4, Granite, OLMo) on frozen evidence on a bigger machine | backup 3 |
| Are the questions hard-coded? | No: a planner model writes them per idea (12 of 13 in the case study); code checks each one and uses a template only where the planner leaves a gap | slide 8 |
| Does the agentic layer help? | It changes what gets asked first and which findings count (what each agent did is on slide 13); free search still limits how much evidence exists; about 10 more calls per run | slide 13 |
| How do you know the verdict is right? | We don't, in general; we check each step, measure the checks, and the verdict is conditional with experiments to settle it | report 10 |
| Different business types? | Consumer app, B2B subscription, marketplace, services, hardware: each adds its own research queries and economics caveats | backup 4 |
| Private-company financials? | Crunchbase, Glassdoor, news, SEC EDGAR; only what public pages show, labelled as estimates; a Glassdoor salary page was used in a real run | backup 4 |
| Biggest weakness? | Meaning: small models reading short passages still misjudge what a source supports; the 7B answer rate varies run to run | slide 12 |

## 7. Day-of checklist

- [ ] Open the .pptx on the presenting laptop; check slide 11's video plays and the notes show in presenter view.
- [ ] Copy the .pdf and .mp4 to a USB stick or the cloud as backup.
- [ ] One full run-through with a timer; mark where you are at the demo.
- [ ] Decide who takes which questions (default: the speaker of the related slide).
- [ ] If showing the live app: `ollama serve`, `streamlit run app.py`, open the saved climbing report before the talk.
- [ ] Close notifications and other apps; set the display to mirror or presenter view.
