# Presenter guide: AI Startup Co-Founder

Everything needed to give the final presentation: files, who says what, the full script with timings, the demo, likely questions and a day-of checklist. The script below is generated from the deck's speaker notes, so the two always match.

## 1. Files

| File | Use |
| --- | --- |
| `Final_Presentation_AI_Startup_CoFounder.pptx` | The deck; the demo video is embedded on slide 12, speaker notes on every slide |
| `Final_Presentation_AI_Startup_CoFounder.pdf` | Backup if PowerPoint or Keynote is not available (no video) |
| `Demo_AI_Startup_CoFounder.mp4` | The demo on its own, in case the embedded video does not play |
| `Final_Project_Report_AI_Startup_CoFounder.docx` | The written report, in the course template; also `docs/REPORT.md` |
| `PRESENTER_GUIDE.md` | This guide |

Nothing needs a network connection: the video is embedded, and the live app (section 5) runs on a laptop.

## 2. Timing and speakers

14 timed slides, 9:35 in total, under the 10-minute limit with about 25 seconds to spare. Six backup slides follow the close for questions.

| Speaker (suggested) | Slides | Time | Ends at |
| --- | --- | --- | --- |
| Owen Liston | 1-5 | 2:50 | 2:50 |
| Jacob Barry | 6-8 | 2:05 | 4:55 |
| Srivathsan Badrinarayanan | 9-11 | 2:05 | 7:00 |
| Jimmy Wang | 12-14 | 2:35 | 9:35 |

Checkpoints for rehearsal: the demo starts at about 7:00; the last slide starts by 8:55. If you are more than 20 seconds behind at the demo, on slide 6 name only the four stages, and skip the right-hand card on slide 10.

## 3. Script, slide by slide

### 1. AI Startup Co-Founder  (0:20, at 0:00, Owen Liston)

Hi, we're Agents of Chaos. Our project is the AI Startup Co-Founder: give it a one-line business idea and it gives back a short report you can actually check. We'll use one real idea throughout, a climbing-partner app in Pittsburgh.

### 2. Founders can't check what a chatbot tells them  (0:35, at 0:20, Owen Liston)

Who is this for? First-time founders: people with an idea, no business training, and maybe a month to decide whether it's worth it. Today they piece research together from forums, app stores and company websites. They don't know which assumption could sink the idea. And if they ask a chatbot, they get a confident answer they can't check.

### 3. What success looks like  (0:25, at 0:55, Owen Liston)

What does success look like? Five things every report must get right, and we score every run against them. Only relevant sources. Every number traceable to the data. No false claims, which is the hardest one, and we'll come back to it. Experiments with a clear pass or fail line, so the founder knows when to build, change or stop. And under 30 minutes on a laptop with free tools. If all five hold, a founder can trust the first pass enough to act on it.

### 4. Our solution: a co-founder that shows its work  (0:30, at 1:20, Owen Liston)

Our solution is a co-founder that shows its work. You type one line and get back a two-to-four page decision memo. In between, it researches like an analyst, checks every finding against its source, and ends with a decision and a cheap first experiment. It's free: an open model on your laptop and free web search. Throughout the talk we'll follow one real idea: a social app that helps adult indoor climbers in Pittsburgh find climbing partners.

### 5. Agents propose, code decides  (1:00, at 1:50, Owen Liston)

Here's how it works. The top bar is our orchestrator, plain Python. White boxes are AI agents, each one small model call with one job; grey boxes are our own code; orange is the founder. Left to right: the idea, plus a clarifying answer, becomes a list of assumptions. Agents find competitors. Then a planner agent writes the research questions, code picks the one that could most change the verdict, an analyst answers it, and code checks every finding against six rules straight away. Underneath, the dark band is the web search: only code searches, filters and stores the results, and it feeds stages two to four. In the last stage the system challenges itself: a critic re-asks weak answers, a skeptic reads the evidence against, and two judges re-read the decisive claims. Code then works out the numbers, the verdict and the experiments, and the founder's experiment results flow back in.

### 6. What each part does  (0:45, at 2:50, Jacob Barry)

Here's what each box does. Green parts are model agents: they read and write. Grey parts are our code: it decides, searches and does the maths. Orange is the founder. In planning, two agents work out what to research, code lists what must be true, and the founder fills gaps like who pays. For competitors, a planner agent proposes searches, code checks and runs them, agents find and describe competitors, and a fact-checker re-reads their claims. For questions, a planner writes this idea's questions, code picks the one that matters most, an analyst answers from at most six sources, and code checks every finding right away. Finally a critic sends weak answers back, a skeptic reads the evidence against, two judges re-read the decisive claims, and code works out the numbers, the decision and the experiments.

### 7. How the web search works  (0:35, at 3:35, Jacob Barry)

Who does the web search? Not the agents. An agent only asks: a planner proposes a short search, like this one for our climbing idea. Everything in the middle is our own code, with no model: it checks the search is a real one, runs it on DuckDuckGo, Google News, Wikipedia and Hacker News, scores every result against the idea and drops the off-topic ones, like a social-services agency that happens to be called Alternatives, and reads the best page into passages. Then an analyst gets at most six sources, each with an ID, and may cite only those. Why code and not the agent? A small model browsing on its own wanders off topic; this way every source is filtered, stored and traceable.

### 8. Design choice: research that runs on your own laptop  (0:45, at 4:10, Jacob Barry)

Our main design choice: the whole research assistant runs on the founder's own laptop. The idea, the twelve agents, the checks and the memo all live there, on an open model, Qwen 2.5 7B, with no account, key or bill. The only thing that leaves the laptop is short web searches like this one, and the public pages they return. No model provider sees what the founder is working on. A small model is enough because the job is narrow: each call fills in a short form and our code does the reasoning. Bigger wasn't better in our test: 14B answered fewer questions, twice as slowly. And open weights don't change, so results are repeatable. If someone prefers GPT or Claude, it's two settings and every check still runs. The trade-off is that a small model reads meaning less well.

### 9. Case study: a climbing-partner app  (0:40, at 4:55, Srivathsan Badrinarayanan)

Now our running example, start to finish: the climbing-partner app. The app asked who pays, and the founder said climbers, five dollars a month. The planner model then wrote all thirteen research questions for this idea, and here are the first four, in the order our code asked them. Why that order? If climbers don't actually struggle to find partners, nothing else matters, so that question goes first. Then how they find partners today, why similar apps failed, and whether they would pay, plus nine more on market size, channels, cold start, safety and technology.

### 10. Case study: how the agents researched it  (0:40, at 5:35, Srivathsan Badrinarayanan)

How did the agents research it? Code ran 43 searches and read 15 pages. That found 305 results, but only 116 were on topic; the other 131 were dropped before any model saw them. Only two sources made it into the memo as evidence: most questions had no source that answered them, and the report says so rather than guessing. On the agent side: 43 model calls in four and a half minutes, at no cost. The planner wrote all 13 questions, analysts made 23 calls including repeats to check they agree, the skeptic and two judges made four, and the research planner proposed one extra search, which code ran.

### 11. Case study: what it found, what it recommends  (0:45, at 6:15, Srivathsan Badrinarayanan)

What did it find, and what does it recommend? Climbers already look for partners in groups: on a Pittsburgh Facebook page, many post looking for buddies at Ascend. One app, MyClimb, already offers partner finding, alongside free groups and meetups. How often climbers struggle, whether they would pay, and how many climbers there are: no source answered, and the report says so instead of guessing. And the judges stepped in: they ruled that a finding about where to advertise says nothing about whether the idea works, so it no longer counts as support. So the recommendation is: test before building. First, talk to 12 to 15 climbers about the last time they looked for a partner. Then match climbers by hand at one gym for four weeks, and build only if at least 30 climbers a week take part, half find a partner, and 30 percent come back. At five dollars a month, 86 paying climbers would cover the costs.

### 12. Demo: the same idea in the app  (1:10, at 7:00, Jimmy Wang)

DEMO: click the video once; it runs 66 seconds with no sound, so talk over it. This is the case-study run, in the app, in the same order as the slides. 0:01: the model settings: Qwen 2.5 7B through Ollama on this laptop; only web searches go out. 0:13: we type the idea, and the app asks who pays; we answer climbers, five dollars a month. 0:25: the research questions, in the order our code asked them, each written by the planner. 0:36: what it found, with links to the sources. 0:46: the recommendation, test before building, with the break-even of 86 paying users. 0:55: the first experiment, priced at the founder's five dollars, and the form where the founder records the result.

### 13. Results: how the case study measured up  (0:45, at 8:10, Jimmy Wang)

How did that run do against our five goals? Neither of its two cited sources was off topic, and 131 off-topic results were dropped before any model saw them. All 65 numbers in the memo trace back to the data. It produced three experiments, each with a pass or fail line. And it ran in four and a half minutes on a laptop. The fifth goal, no false claims, is only partly met. The report says Grimpar and MyClimb already address the same need. MyClimb does, but Grimpar's source describes route-setting and gym updates, not finding partners. The words matched, so our checks passed it; the fact-checker, which reads meaning, had failed its hidden test in this run, so its verdicts were set aside. Every claim links to its source, so a founder can catch this, but our checks can't yet.

### 14. WHAT WE LEARNED  (0:40, at 8:55, Jimmy Wang)

What did we learn? First, small models work if the questions are small: split the work into narrow calls and let code do the reasoning. Second, evidence is the bottleneck, not the model: free search rarely answers whether people will pay, so the honest output is a cheap test. Third, measure your own safeguards: our agreement vote was quietly deleting good answers until we measured it. And fourth, matching words isn't understanding: our checks catch missing sources and wrong numbers, but not a claim that reads its source wrong. Thank you, we're happy to take questions.

### One model, or many?  (backup, only if asked)

(no notes)

### What does a run cost?  (backup, only if asked)

Backup, if asked. What does a run cost? One agentic run of the climbing idea: 35 model calls, about forty thousand tokens, under five minutes on a current laptop GPU, and zero dollars. Per call, the 7B model reads about 580 tokens a second and writes 27; the 14B model is half as fast and needs twice the memory, so a full 14B run took ten minutes. It is one model server: all twelve roles are prompts to the same 7B weights, one call at a time on one GPU, while searches run in parallel. The 14B model is optional, as a second judge. Grok-1 has 314 billion parameters and needs a multi-GPU server; newer Grok is API-only.

### Would a bigger model help?  (backup, only if asked)

(no notes)

### Does it handle other kinds of business?  (backup, only if asked)

(no notes)

### How is each finding checked?  (backup, only if asked)

Backup. Zooming into one question. On the left, how the evidence is found: code runs the question's searches, including one that looks for evidence against the idea, reads the best page, and picks up to six pieces of evidence, no more than two from one website. Then one analyst call answers, and every finding has to point to the evidence it came from. On the right, what every finding must pass before it reaches the memo. A claim about paying, for example, has to cite text that actually mentions money.

### Do the agents actually help?  (backup, only if asked)

(no notes)

## 4. The demo (slide 12)

Click the video once to play; it runs 66 seconds and has no sound, so talk over it using the chapter list on the slide. If it does not play, open `Demo_AI_Startup_CoFounder.mp4` directly, or show the live app (section 5).

What it shows, in the same order as the slides: the model settings (Qwen 2.5 7B through Ollama on this laptop; only web searches go out); typing the idea and the app asking who pays; a fast-forward card over the run; the research questions in the order code asked them, each written by the planner; what it found, with sources; the recommendation; the first experiment and the form where the founder records a result.

## 5. Running the app live (backup or if asked)

```bash
ollama serve                       # if Ollama is not already running
streamlit run app.py
```

Open a saved report from the sidebar (the climbing idea) instead of starting a new run: a run takes about five minutes on an Apple M5 and longer on older laptops. `python -m startup_cofounder "idea" --mock --offline` shows the report structure in seconds without a model.

## 6. Likely questions

Short answers; the report's section 10 has more. Backups: 1 one model or many, 2 run cost, 3 bigger model, 4 business types, 5 how findings are checked, 6 do the agents help.

| Question | Answer | Where |
| --- | --- | --- |
| Is this really an agent, or a pipeline? | Both by design: code fixes the stage order; inside it twelve model roles make the judgements code cannot, and three loops are open-ended (research planner, decision planner, repairs), all bounded and validated | slides 5-6 |
| Who does the web search, and how? | Only our code: the planners propose queries, code checks and runs them (DuckDuckGo, or Brave/SearXNG if set up, plus Google News, Wikipedia, Hacker News), scores every result against the idea, reads the best page into passages, and gives each analyst at most 6 sources with IDs; 43 searches and 15 page reads in the case study | slides 7, 10 |
| One LLM or many? Who orchestrates? | One Ollama server, one 7B model serving all twelve roles (roles are prompts); our own Python orchestrator; optional 14B second judge loaded alongside | slide 6, backup 1 |
| How many tokens, how long, what GPU? | About 35-45 calls and 40k tokens per run (43 calls, 42k tokens, 4.4 min in the case study); under 5 minutes on an Apple M5 GPU (7.6 s per 7B call, 12.8 s per 14B call); 22 minutes on an older 8 GB laptop; $0 | backup 2 |
| Why not GPT, Claude or Grok? | The research runs on the founder's own laptop: the idea and every model answer stay on the device, only searches go out; a small model is enough because each call is narrow and code does the reasoning; 14B answered fewer questions in twice the time; fixed weights keep results repeatable; Grok-1 is 314B, newer Grok is API-only; a hosted model is two settings | slide 8 |
| Which other open models did you try? | Qwen 2.5 3B, 7B and 14B; `scripts/compare_models.py` runs twelve (Llama, Mistral, Gemma, Qwen 3, Phi-4, Granite, OLMo) on frozen evidence on a bigger machine | backup 3 |
| Are the questions hard-coded? | No: a planner model writes them for each idea (13 of 13 in the case study). Each assumption comes with a draft that says what the memo needs; the planner rewrites every one, with a focused call for any it skips. Draft text is used only if the model fails outright | slides 9-10 |
| Does the agentic layer help? | It changes what gets asked first and which findings count (what the agents did in the case study is on slide 10; tests on backup 6); free search still limits how much evidence exists | slide 10, backup 6 |
| How do you know the verdict is right? | We don't, in general; we check each step, measure the checks, and the verdict is conditional with experiments to settle it | report 10 |
| Different business types? | Consumer app, B2B subscription, marketplace, services, hardware: each adds its own research queries and economics caveats | backup 4 |
| Private-company financials? | Crunchbase, Glassdoor, news, SEC EDGAR; only what public pages show, labelled as estimates; a Glassdoor salary page was used in a real run | backup 4 |
| Biggest weakness? | Meaning: small models reading short passages still misjudge what a source supports; the 7B answer rate varies run to run | slide 13 |

## 7. Day-of checklist

- [ ] Open the .pptx on the presenting laptop; check slide 12's video plays and the notes show in presenter view.
- [ ] Copy the .pdf and .mp4 to a USB stick or the cloud as backup.
- [ ] One full run-through with a timer; mark where you are at the demo.
- [ ] Decide who takes which questions (default: the speaker of the related slide).
- [ ] If showing the live app: `ollama serve`, `streamlit run app.py`, open the saved climbing report before the talk.
- [ ] Close notifications and other apps; set the display to mirror or presenter view.
