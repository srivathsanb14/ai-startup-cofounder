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

14 timed slides, 9:45 in total, under the 10-minute limit with about 15 seconds to spare. Two backup slides follow the close for questions.

| Speaker (suggested) | Slides | Time | Ends at |
| --- | --- | --- | --- |
| Owen Liston | 1-4 | 2:00 | 2:00 |
| Jacob Barry | 5-7 | 2:35 | 4:35 |
| Srivathsan Badrinarayanan | 8-10 | 2:30 | 7:05 |
| Jimmy Wang | 11-14 | 2:40 | 9:45 |

Checkpoints for rehearsal: the demo starts at about 4:35; the close starts by 9:20. If you are more than 20 seconds behind at the demo, shorten slide 6 to its left panel and slide 10 to the four numbers.

## 3. Script, slide by slide

### 1. AI Startup Co-Founder  (0:20, at 0:00, Owen Liston)

Hi, we're Agents of Chaos. Our project is the AI Startup Co-Founder: you give it a one-line business idea, and it gives back a short report you can actually check. We'll follow one real idea the whole way: a climbing-partner app in Pittsburgh.

### 2. Founders can't check what a chatbot tells them  (0:40, at 0:20, Owen Liston)

Who is this for? First-time founders: engineers, designers and students with an idea, no business training, and about a month to decide. The research is scattered across forums, app stores and vendor sites; they don't know which assumption could sink the idea; and a chatbot gives a confident answer with no sources they can check.

### 3. Success: a first pass a founder can trust  (0:30, at 1:00, Owen Liston)

So what would success look like? It means a quick first pass a founder can trust and act on. We turned that into five goals we can check on every report: no off-topic sources, every number traceable, no false claims, experiments with clear pass or fail lines, and under 30 minutes on an 8 GB laptop. We'll come back to these five.

### 4. Our solution: a co-founder that shows its work  (0:30, at 1:30, Owen Liston)

Our solution is a research co-founder that shows its work. One line in, a two-to-four page decision memo out. It researches like an analyst, about a dozen questions searched on the open web, including evidence against the idea; it checks every finding against its source; and it ends in a decision with cheap experiments. Free: an open model on a laptop and free search.

### 5. Agents propose, code decides  (1:05, at 2:00, Jacob Barry)

Here's the whole system. Across the top, the orchestrator: our own Python, one model server. White boxes are agents, each a small model call with its own role and schema. Grey boxes are our code: fixed rules, no AI, so the same input always gives the same output. Orange is the founder. The founder's idea comes in on the left, with up to three clarifying answers, and becomes about nine assumptions. For competitors, a research planner proposes searches that code validates, and names count only if the evidence shows them. Then the heart of it: a question planner writes this idea's questions, and before every question, our decision planner works out which assumption could still flip the verdict and asks about that one next, re-ranking after each answer. In stage four the system argues with itself: a skeptic searches for evidence against the top assumptions, and two judges, the 7B and the 14B model, re-read every finding that moves the verdict. Code does the economics, verdict and experiments, and the founder's experiment results flow back into the verdict.

### 6. The model asks, code checks  (0:45, at 3:05, Jacob Barry)

The model asks, code checks. On the left, questions the planner model wrote for the climbing idea, in its own terms: how often climbers need a partner, what is wrong with what they use now, whether they would pay, and a new one, whether enough climbers visit the same gyms at the same times. Code accepted a question only if it tests a real assumption, is a real question and has two usable searches. In the middle: code runs those searches, including one against the idea, picks at most six pieces of evidence, and one analyst call answers. The analyst never searches itself. On the right, what every finding must pass before it reaches the memo.

### 7. One idea, from a sentence to a decision  (0:45, at 3:50, Jacob Barry)

Now one real run, input to decision. A social app that helps adult indoor climbers in Pittsburgh find partners. Riskiest assumptions: the need is real, people would pay, enough climbers nearby. Research finds climbers already use Reddit threads and Meetup groups. On paying it found no good evidence and says so. A solo founder with about 150 dollars a month of costs needs about 35 paying users. The orange box is the next step, picked by our code: pair climbers by hand at one gym for four weeks, and build only if 30 climbers a week take part, half find a partner, and 30 percent come back.

### 8. Demo  (1:05, at 4:35, Srivathsan Badrinarayanan)

DEMO: click the video once to play; 63 seconds, no sound, so talk over it. 0:00: we type the climbing idea, and the app asks who pays; we answer: climbers, five dollars a month. 0:14: we press Research. A full run takes about five minutes, so we skip ahead to the finished run of this exact idea. 0:19: the recommendation, validate first, with the break-even and the first experiment. 0:25: the questions: each one says whether the planner wrote or rewrote it, and links to its sources; how climbers find partners today is answered from Reddit and Meetup. 0:36: Agent decisions: the order the decision planner chose, the skeptic's evidence against paying, and the two judges, both passing their control item and changing two stances. 0:50: the experiments, priced at the founder's five dollars, and the form where the founder records a result to update the verdict.

### 9. Design choice: an open model, not GPT or Claude  (0:45, at 5:40, Srivathsan Badrinarayanan)

Our key design choice: an open model on the laptop, not GPT or Claude over an API. Not because of cost: a run is twenty to forty thousand tokens, cents on an API. Four reasons. The founder's unlaunched idea never goes to a model provider. Open weights don't change, so our measurements stay valid. The job is narrow and the model is enough: every call in our recorded runs returned valid JSON on the first try. And nothing to sign up for, which was our brief. What we give up: reading meaning, our main failure. We also compared model sizes; results in a moment.

### 10. A run costs $0 and about five minutes  (0:40, at 6:25, Srivathsan Badrinarayanan)

What does a run cost? One agentic run of the climbing idea: 35 model calls, about forty thousand tokens, under five minutes on a current laptop GPU, and zero dollars. Per call, the 7B model reads about 580 tokens a second and writes 27; the 14B model is half as fast and needs twice the memory, so a full 14B run took ten minutes. It is one model server: all twelve roles are prompts to the same 7B weights, one call at a time on one GPU, while searches run in parallel. The 14B model is optional, as a second judge. Grok-1 has 314 billion parameters and needs a multi-GPU server; newer Grok is API-only.

### 11. 4 of 5 goals met, and the miss matters most  (0:40, at 7:05, Jimmy Wang)

The test against our five goals, from a full 7B run. No off-topic sources among 43 citations. Every memo number passed the number check. Three experiments with pass lines. Twenty-two minutes on an older 8 GB laptop. Four of five. We missed no false claims: twice the report treated competitors' own pages as proof that climbers have the problem. That's the goal that matters most for trust.

### 12. The agents change which evidence counts  (0:55, at 7:45, Jimmy Wang)

Two experiments, both on frozen evidence: searches are cached, so each pair of runs reads exactly the same web pages. Left, the agentic layer. It did not change how many questions were answered, two either way; it changed which findings count. The judges re-read every decisive finding. Run alone on the layer-off run, they caught an outdoor-climbing post counted as proof of enough indoor climbers, but missed 'competitor apps exist' as proof of the problem. Right, model size. 14B kept the two right competitors but answered fewer questions and took twice as long. Earlier, 3B scored 12 of 27 against 7B's 20. One run each, and 7B alone varied from zero to four answers, so these are first looks, not verdicts.

### 13. How a false claim still gets through  (0:40, at 8:40, Jimmy Wang)

The limitation, from the 3B run. The report said climbers in Pittsburgh will pay, citing a Reddit post about outdoor partners, with nothing about money. It passed: on topic, local, properly cited. Our checks match words, not meaning. A rule now blocks this exact case, and the judges re-read decisive findings, but they are small models too: they caught one overstatement and missed another. A founder should still open the key sources.

### 14. TAKEAWAY  (0:25, at 9:20, Jimmy Wang)

To wrap up: one line in, and out comes a sourced, checked decision memo in about five minutes, free, on a laptop. Agents propose and code decides: a planner writes the questions, code asks first whatever could change the verdict, and a skeptic and two judges challenge the findings before the founder sees them. Its weakness is meaning, and we measure it. The code is on GitHub. Thank you, happy to take questions.

### Backup: one model server, many roles  (backup, only if asked)

(no notes)

### Backup: business types and financial sources  (backup, only if asked)

(no notes)

## 4. The demo (slide 8)

Click the video once to play; it runs 1:05 and has no sound, so talk over it using the chapter list on the slide. If it does not play, open `Demo_AI_Startup_CoFounder.mp4` directly, or show the live app (section 5).

What it shows, in order: typing the idea; the app asking who pays and the answer; the live research log (question planner, decision values); a fast-forward card; the finished report with the recommendation; research questions marked as written or rewritten by the planner, with their sources; the Agent decisions tab (question order, skeptic, judges); the Experiments tab and the form where the founder records a result.

## 5. Running the app live (backup or if asked)

```bash
ollama serve                       # if Ollama is not already running
streamlit run app.py
```

Open a saved report from the sidebar (the climbing idea) instead of starting a new run: a run takes about five minutes on an Apple M5 and longer on older laptops. `python -m startup_cofounder "idea" --mock --offline` shows the report structure in seconds without a model.

## 6. Likely questions

Short answers; the report's section 10 has more. Point at the backup slides where useful.

| Question | Answer | Where |
| --- | --- | --- |
| Is this really an agent, or a pipeline? | Both by design: code fixes the stage order; inside it twelve model roles make the judgements code cannot, and three loops are open-ended (research planner, decision planner, repairs), all bounded and validated | slide 5 |
| One LLM or many? Who orchestrates? | One Ollama server, one 7B model serving all twelve roles (roles are prompts); our own Python orchestrator; optional 14B second judge loaded alongside | backup B1 |
| How many tokens, how long, what GPU? | About 35 calls and 40k tokens per run; under 5 minutes on an Apple M5 GPU (7.6 s per 7B call, 12.8 s per 14B call); 22 minutes on an older 8 GB laptop; $0 | slide 10 |
| Why not GPT, Claude or Grok? | Not cost (cents per run): the founder's idea never goes to a provider, fixed weights keep our measurements valid, the narrow job needs no frontier model; Grok-1 is 314B, newer Grok is API-only; a hosted model is two settings | slide 9 |
| Which other open models did you try? | Qwen 2.5 3B, 7B and 14B; `scripts/compare_models.py` runs twelve (Llama, Mistral, Gemma, Qwen 3, Phi-4, Granite, OLMo) on frozen evidence on a bigger machine | slide 12 |
| Are the questions hard-coded? | No: a planner model writes them per idea; code checks they test a real assumption and keeps a template catalogue only as fallback | slide 6 |
| Does the agentic layer help? | It changes which findings count (judges corrected one overstated assumption, missed one); it did not raise the answer rate; 10 more calls | slide 12 |
| How do you know the verdict is right? | We don't, in general; we check each step, measure the checks, and the verdict is conditional with experiments to settle it | report 10 |
| Different business types? | Consumer app, B2B subscription, marketplace, services, hardware: each adds its own research queries and economics caveats | backup B2 |
| Private-company financials? | Crunchbase, Glassdoor, news, SEC EDGAR; only what public pages show, labelled as estimates; a Glassdoor salary page was used in a real run | backup B2 |
| Biggest weakness? | Meaning: small models reading short passages still misjudge what a source supports; the 7B answer rate varies run to run | slide 13 |

## 7. Day-of checklist

- [ ] Open the .pptx on the presenting laptop; check slide 8's video plays and the notes show in presenter view.
- [ ] Copy the .pdf and .mp4 to a USB stick or the cloud as backup.
- [ ] One full run-through with a timer; mark where you are at the demo.
- [ ] Decide who takes which questions (default: the speaker of the related slide).
- [ ] If showing the live app: `ollama serve`, `streamlit run app.py`, open the saved climbing report before the talk.
- [ ] Close notifications and other apps; set the display to mirror or presenter view.
