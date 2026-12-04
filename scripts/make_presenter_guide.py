#!/usr/bin/env python3
# Regenerate presentation/PRESENTER_GUIDE.md from the deck's speaker notes (needs: pip install python-pptx).
#   python scripts/make_presenter_guide.py presentation/Final_Presentation_AI_Startup_CoFounder.pptx presentation/PRESENTER_GUIDE.md
"""Generate presentation/PRESENTER_GUIDE.md from the deck's speaker notes plus the fixed sections below.

    python guide_gen.py <deck.pptx> <out.md>
"""
import re
import sys

from pptx import Presentation

deck, out = sys.argv[1], sys.argv[2]
prs = Presentation(deck)
slides = []
for i, s in enumerate(prs.slides, 1):
    title = ""
    for sh in s.shapes:
        if sh.has_text_frame and sh.is_placeholder:
            title = sh.text_frame.text.strip()
            break
    if not title:
        texts = [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
        title = texts[0].split("\n")[0] if texts else "Slide %d" % i
    notes = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
    m = re.match(r"\[(\d+):(\d\d)\]\s*", notes)
    secs = int(m.group(1)) * 60 + int(m.group(2)) if m else 0
    slides.append((i, title, secs, notes[m.end():] if m else notes))

SPEAKERS = {  # suggested split; swap names freely, keep the blocks
    "Owen Liston": range(1, 6),
    "Jacob Barry": range(6, 9),
    "Srivathsan Badrinarayanan": range(9, 12),
    "Jimmy Wang": range(12, 15),
}


def speaker(n):
    return next((k for k, r in SPEAKERS.items() if n in r), "anyone (backup)")


def mmss(s):
    return "%d:%02d" % (s // 60, s % 60)


timed = [x for x in slides if x[2]]
total = sum(x[2] for x in timed)
L = ["# Presenter guide: AI Startup Co-Founder", "",
     "Everything needed to give the final presentation: files, who says what, the full script with timings, the "
     "demo, likely questions and a day-of checklist. The script below is generated from the deck's speaker notes, "
     "so the two always match.", "",
     "## 1. Files", "",
     "| File | Use |", "| --- | --- |",
     "| `Final_Presentation_AI_Startup_CoFounder.pptx` | The deck; the demo video is embedded on slide 12, speaker notes on every slide |",
     "| `Final_Presentation_AI_Startup_CoFounder.pdf` | Backup if PowerPoint or Keynote is not available (no video) |",
     "| `Demo_AI_Startup_CoFounder.mp4` | The demo on its own, in case the embedded video does not play |",
     "| `Final_Project_Report_AI_Startup_CoFounder.docx` | The written report, in the course template; also `docs/REPORT.md` |",
     "| `PRESENTER_GUIDE.md` | This guide |", "",
     "Nothing needs a network connection: the video is embedded, and the live app (section 5) runs on a laptop.", "",
     "## 2. Timing and speakers", "",
     "%d timed slides, %s in total, under the 10-minute limit with about %d seconds to spare. Six backup slides "
     "follow the close for questions." % (len(timed), mmss(total), 600 - total), "",
     "| Speaker (suggested) | Slides | Time | Ends at |", "| --- | --- | --- | --- |"]
t = 0
for name, r in SPEAKERS.items():
    part = sum(x[2] for x in timed if x[0] in r)
    t += part
    L.append("| %s | %d-%d | %s | %s |" % (name, r.start, r.stop - 1, mmss(part), mmss(t)))
L += ["", "Checkpoints for rehearsal: the demo starts at about %s; the last slide starts by %s. If you are more than 20 "
      "seconds behind at the demo, on slide 6 name only the four stages, and skip the right-hand card on slide 10." % (
          mmss(sum(x[2] for x in timed if x[0] < 12)), mmss(sum(x[2] for x in timed if x[0] < 14))), "",
      "## 3. Script, slide by slide", ""]
t = 0
for n, title, secs, notes in slides:
    if secs:
        L.append("### %d. %s  (%s, at %s, %s)" % (n, title, mmss(secs), mmss(t), speaker(n)))
        t += secs
    else:
        L.append("### %s  (backup, only if asked)" % title)
    L += ["", notes or "(no notes)", ""]
L += ["## 4. The demo (slide 12)", "",
      "Click the video once to play; it runs %s and has no sound, so talk over it using the chapter list on the "
      "slide. If it does not play, open `Demo_AI_Startup_CoFounder.mp4` directly, or show the live app (section 5)." % "66 seconds", "",
      "What it shows, in the same order as the slides: the model settings (Qwen 2.5 7B through Ollama on this laptop; "
      "only web searches go out); typing the idea and the app asking who pays; a fast-forward card over the run; the "
      "research questions in the order code asked them, each written by the planner; what it found, with sources; the "
      "recommendation; the first experiment and the form where the founder records a result.", "",
      "## 5. Running the app live (backup or if asked)", "",
      "```bash", "ollama serve                       # if Ollama is not already running", "streamlit run app.py",
      "```", "",
      "Open a saved report from the sidebar (the climbing idea) instead of starting a new run: a run takes about five "
      "minutes on an Apple M5 and longer on older laptops. `python -m startup_cofounder \"idea\" --mock --offline` "
      "shows the report structure in seconds without a model.", "",
      "## 6. Likely questions", "",
      "Short answers; the report's section 10 has more. Backups: 1 one model or many, 2 run cost, 3 bigger model, 4 business types, 5 how findings are checked, 6 do the agents help.", "",
      "| Question | Answer | Where |", "| --- | --- | --- |",
      "| Is this really an agent, or a pipeline? | Both by design: code fixes the stage order; inside it twelve model roles make the judgements code cannot, and three loops are open-ended (research planner, decision planner, repairs), all bounded and validated | slides 5-6 |",
      "| Who does the web search, and how? | Only our code: the planners propose queries, code checks and runs them (DuckDuckGo, or Brave/SearXNG if set up, plus Google News, Wikipedia, Hacker News), scores every result against the idea, reads the best page into passages, and gives each analyst at most 6 sources with IDs; 43 searches and 15 page reads in the case study | slides 7, 10 |",
      "| One LLM or many? Who orchestrates? | One Ollama server, one 7B model serving all twelve roles (roles are prompts); our own Python orchestrator; optional 14B second judge loaded alongside | slide 6, backup 1 |",
      "| How many tokens, how long, what GPU? | About 35-45 calls and 40k tokens per run (43 calls, 42k tokens, 4.4 min in the case study); under 5 minutes on an Apple M5 GPU (7.6 s per 7B call, 12.8 s per 14B call); 22 minutes on an older 8 GB laptop; $0 | backup 2 |",
      "| Why not GPT, Claude or Grok? | The research runs on the founder's own laptop: the idea and every model answer stay on the device, only searches go out; a small model is enough because each call is narrow and code does the reasoning; 14B answered fewer questions in twice the time; fixed weights keep results repeatable; Grok-1 is 314B, newer Grok is API-only; a hosted model is two settings | slide 8 |",
      "| Which other open models did you try? | Qwen 2.5 3B, 7B and 14B; `scripts/compare_models.py` runs twelve (Llama, Mistral, Gemma, Qwen 3, Phi-4, Granite, OLMo) on frozen evidence on a bigger machine | backup 3 |",
      "| Are the questions hard-coded? | No: a planner model writes them for each idea (13 of 13 in the case study). Each assumption comes with a draft that says what the memo needs; the planner rewrites every one, with a focused call for any it skips. Draft text is used only if the model fails outright | slides 9-10 |",
      "| Does the agentic layer help? | It changes what gets asked first and which findings count (what the agents did in the case study is on slide 10; tests on backup 6); free search still limits how much evidence exists | slide 10, backup 6 |",
      "| How do you know the verdict is right? | We don't, in general; we check each step, measure the checks, and the verdict is conditional with experiments to settle it | report 10 |",
      "| Different business types? | Consumer app, B2B subscription, marketplace, services, hardware: each adds its own research queries and economics caveats | backup 4 |",
      "| Private-company financials? | Crunchbase, Glassdoor, news, SEC EDGAR; only what public pages show, labelled as estimates; a Glassdoor salary page was used in a real run | backup 4 |",
      "| Biggest weakness? | Meaning: small models reading short passages still misjudge what a source supports; the 7B answer rate varies run to run | slide 13 |", "",
      "## 7. Day-of checklist", "",
      "- [ ] Open the .pptx on the presenting laptop; check slide 12's video plays and the notes show in presenter view.",
      "- [ ] Copy the .pdf and .mp4 to a USB stick or the cloud as backup.",
      "- [ ] One full run-through with a timer; mark where you are at the demo.",
      "- [ ] Decide who takes which questions (default: the speaker of the related slide).",
      "- [ ] If showing the live app: `ollama serve`, `streamlit run app.py`, open the saved climbing report before the talk.",
      "- [ ] Close notifications and other apps; set the display to mirror or presenter view.", ""]
open(out, "w").write("\n".join(L))
print("wrote", out, "timed", len(timed), mmss(total))
