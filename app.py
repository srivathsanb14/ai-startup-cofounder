"""Streamlit UI:  streamlit run app.py

Run a new assessment, or open a saved one. Both are shown from the same validated report model (saved runs without
question data are re-rendered from their saved evidence): a summary dashboard, every research question with its
evidence, the experiments, the full decision memo and appendix, and diagnostics, with downloads for each.
"""
import html
import json
import queue
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import streamlit as st

from startup_cofounder import founder
from startup_cofounder.cli import describe_event
from startup_cofounder.config import Config
from startup_cofounder.pipeline import Pipeline
from startup_cofounder.render import model_for, render
from startup_cofounder.text import domain, short

st.set_page_config(page_title="AI Startup Co-Founder", page_icon="◆", layout="wide")

CSS = """
<style>
#MainMenu, footer, [data-testid="stDecoration"] {display: none;}
[data-testid="stAppViewBlockContainer"], .block-container {padding-top: 2.2rem; max-width: 1180px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.eyebrow {font-size: .78rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; color: #6B7A73;
          margin-bottom: .25rem;}
.hero h1 {font-size: 2.5rem; line-height: 1.15; margin: 0 0 .5rem 0; color: #17382E;}
.hero p {font-size: 1.08rem; color: #4A5852; max-width: 760px;}
.brand {display: flex; align-items: center; gap: .6rem; margin-bottom: 1.4rem;}
.brand .mark {width: 34px; height: 34px; border-radius: 9px; background: #17382E; color: #F2A93B; display: flex;
              align-items: center; justify-content: center; font-weight: 800; font-size: 1.05rem;}
.brand .name {font-weight: 700; color: #17382E; line-height: 1.1;}
.brand .sub {font-size: .78rem; color: #6B7A73;}
.card {border: 1px solid #DCE5E0; border-radius: 12px; padding: 1.05rem 1.2rem; background: #FFFFFF; height: 100%;}
.card.tint {background: #F3F6F4; border-color: #F3F6F4;}
.card h4 {margin: .1rem 0 .35rem 0; font-size: 1.02rem; color: #17382E;}
.card p {margin: 0; color: #4A5852; font-size: .93rem;}
.step-n {display: inline-block; width: 26px; height: 26px; border-radius: 50%; background: #237A60; color: #fff;
         text-align: center; line-height: 26px; font-weight: 700; font-size: .85rem; margin-bottom: .55rem;}
.verdict {border-radius: 14px; padding: 1.2rem 1.4rem; color: #fff; background: #17382E;}
.verdict .label {font-size: .75rem; letter-spacing: .09em; text-transform: uppercase; opacity: .75; font-weight: 700;}
.verdict .value {font-size: 1.9rem; font-weight: 800; margin: .15rem 0 .35rem 0;}
.verdict .why {font-size: .95rem; opacity: .9;}
.verdict .chip {display: inline-block; padding: .12rem .6rem; border-radius: 99px; font-size: .78rem; font-weight: 700;
                margin-left: .5rem; vertical-align: middle;}
.metric {border: 1px solid #DCE5E0; border-radius: 12px; padding: .9rem 1.05rem; height: 100%;}
.metric .k {font-size: .78rem; color: #6B7A73; font-weight: 600; text-transform: uppercase; letter-spacing: .05em;}
.metric .v {font-size: 1.65rem; font-weight: 800; color: #17382E; margin: .15rem 0 .1rem 0;}
.metric .s {font-size: .85rem; color: #6B7A73;}
.pill {display: inline-block; padding: .14rem .62rem; border-radius: 99px; font-size: .76rem; font-weight: 700;
       white-space: nowrap;}
.pill.ok {background: #E3F0EA; color: #1C6B52;} .pill.part {background: #FCEFDC; color: #9A5B07;}
.pill.no {background: #F1F3F2; color: #6B7A73;} .pill.bad {background: #FBE9E6; color: #A8321F;}
.cond {border-radius: 12px; padding: .9rem 1.05rem; height: 100%;}
.cond.go {background: #E3F0EA;} .cond.mod {background: #FCEFDC;} .cond.stop {background: #FBE9E6;}
.cond b {display: block; margin-bottom: .2rem; color: #17382E;}
.cond span {color: #3B4843; font-size: .92rem;}
.q {border: 1px solid #DCE5E0; border-radius: 12px; padding: .95rem 1.15rem; margin-bottom: .7rem;}
.q .head {display: flex; justify-content: space-between; gap: 1rem; align-items: flex-start;}
.q .qid {font-size: .75rem; color: #6B7A73; font-weight: 700; letter-spacing: .05em;}
.q .text {font-weight: 700; color: #17382E; margin: .1rem 0 .4rem 0;}
.q .ans {color: #3B4843; font-size: .93rem; margin-bottom: .45rem;}
.q .meta {font-size: .8rem; color: #6B7A73;}
.title {font-size: 1.75rem; font-weight: 800; color: #17382E; line-height: 1.25; margin: .2rem 0 1rem 0;}
.src, .src:hover {text-decoration: none !important;}
.src {display: inline-block; background: #F3F6F4; border-radius: 6px; padding: .05rem .45rem; margin: .1rem .2rem 0 0;
      font-size: .78rem; color: #237A60; text-decoration: none;}
.alt {font-size: .92rem; color: #3B4843; margin: .3rem 0;}
.finding {border-left: 3px solid #237A60; padding: .1rem 0 .1rem .75rem; margin: .55rem 0;}
.finding .t {font-weight: 700; color: #17382E;}
.finding .i {color: #4A5852; font-size: .92rem; margin-top: .15rem;}
.exp {border: 1px solid #DCE5E0; border-radius: 12px; padding: 1rem 1.2rem; margin-bottom: .8rem;}
.exp .grid {display: grid; grid-template-columns: 1fr 1fr 1fr; gap: .8rem; margin-top: .6rem;}
.exp .grid div {background: #F3F6F4; border-radius: 9px; padding: .55rem .7rem; font-size: .88rem; color: #3B4843;}
.exp .grid b {display: block; font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; color: #6B7A73;}
div[data-testid="stTabs"] button p {font-size: .98rem; font-weight: 600;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

E = html.escape
VERDICTS = {"proceed": ("Proceed", "#237A60"), "validate_first": ("Test before building", "#C77612"),
            "modify_concept": ("Modify the concept", "#C77612"), "abandon_current_approach": ("Rethink the approach", "#C2412F")}
STATUS = {"answered": ("Answered", "ok"), "partial": ("Partly answered", "part"),
          "insufficient": ("Not enough evidence", "no")}


def _plain_dollars(text: str) -> str:
    """Streamlit renders text between two dollar signs as LaTeX; the memo uses $ only for money."""
    return text.replace("$", "\\$")


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:] + ("" if text.endswith(".") or not text else ".")


def _html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def _sources(ids, sources, limit=4) -> str:
    links = []
    for sid in list(dict.fromkeys(ids or []))[:limit]:
        url = (sources.get(sid) or {}).get("url", "")
        if url:
            links.append('<a class="src" href="%s" target="_blank">%s · %s</a>' % (E(url), E(sid), E(domain(url))))
    return "".join(links)


def _metric(col, key, value, sub) -> None:
    col.markdown('<div class="metric"><div class="k">%s</div><div class="v">%s</div><div class="s">%s</div></div>'
                 % (E(key), E(value), E(sub)), unsafe_allow_html=True)


def show(data: dict, stem: str, path: Optional[Path] = None) -> None:
    model = model_for(data)
    memo, appendix = render(model, data)
    syn, brief, econ = model["synthesis"], model.get("brief") or {}, model.get("economics") or {}
    sources = model.get("sources") or {}
    questions = list(model["questions"].values())

    when = str(model.get("generated") or data.get("created") or "")[:10]
    models = (data.get("run_info") or {}).get("models") or {}
    _html('<div class="eyebrow">Decision memo · %s%s</div>' % (E(when), (" · " + E(models.get("main", ""))) if models else ""))
    _html('<div class="title">%s</div>' % E(short(brief.get("founder_statement") or model.get("idea") or data.get("idea", ""), 150)))
    if model.get("evidence_mode") == "saved_extractive":
        st.info("Regenerated from saved evidence without new searches or model calls.")

    v = syn["verdict"]
    label, colour = VERDICTS.get(v["verdict"], (v["verdict"].replace("_", " ").capitalize(), "#237A60"))
    _html('<div class="verdict" style="border-left: 8px solid %s"><div class="label">Recommendation</div>'
          '<div class="value">%s</div><div class="why">%s</div></div>'
          % (colour, E(label), E(_sentence(v.get("reason", "")))))
    st.write("")

    answered = sum(q["status"] in ("answered", "partial") for q in questions)
    comps = (model.get("competition") or {}).get("rows") or []
    base = (econ.get("scenarios") or {}).get(econ.get("base_scenario") or "", {})
    first = (syn.get("experiments") or [{}])[0]
    m1, m2, m3, m4 = st.columns(4)
    _metric(m1, "Questions answered", "%d of %d" % (answered, len(questions)), "with evidence that passed the checks")
    _metric(m2, "Alternatives found", str(len(comps)), "verified competitors and substitutes")
    _metric(m3, "Break-even", str(base.get("breakeven_paying", "n/a")),
            "paying users cover $%s a month" % int(base.get("fixed_monthly") or 0))
    _metric(m4, "First experiment", first.get("duration", "n/a"), short(first.get("cost", ""), 30))
    st.write("")

    t_sum, t_q, t_exp, t_agent, t_memo, t_diag = st.tabs(["Summary", "Research questions", "Experiments",
                                                          "Agent decisions", "Full memo", "Diagnostics"])
    with t_sum:
        left, right = st.columns([3, 2], gap="large")
        with left:
            _html('<div class="eyebrow">Key findings</div>')
            for f in syn.get("key_findings") or []:
                _html('<div class="finding"><div class="t">%s</div><div class="i">%s</div><div class="i"><i>So:</i> %s'
                      '</div></div>' % (E(f.get("title", "")), E(f.get("finding", "")), E(f.get("implication", ""))))
        with right:
            _html('<div class="eyebrow">What would change the decision</div>')
            for cls, key, name in (("go", "proceed_if", "Proceed if"), ("mod", "modify_if", "Modify if"),
                                   ("stop", "stop_if", "Stop if")):
                if v.get(key):
                    _html('<div class="cond %s"><b>%s</b><span>%s</span></div>' % (cls, name, E(v[key])))
                    st.write("")
            if comps:
                _html('<div class="eyebrow">Alternatives</div>')
                for r in comps[:6]:
                    _html('<div class="alt">%s <span class="pill no">%s</span> <span class="pill no">%s</span></div>'
                          % (E(r.get("name", "")), E(r.get("relation", "")), E(r.get("price_short") or "price unknown")))
    with t_q:
        st.caption("Each question gets its own searches (including one that looks for evidence against the idea) "
                   "and one small model call. A finding counts only if its sources pass every check.")
        for q in questions:
            name, cls = STATUS.get(q["status"], (q["status"].replace("_", " ").capitalize(), "no"))
            kept = [f for f in q.get("findings") or [] if f.get("role") == "finding"]
            ids = [i for f in kept for i in f.get("source_ids") or []] or q.get("packet") or []
            searches = q.get("queries") or []
            origin = {"model": "written by the planner", "model-rewritten": "written by the planner"}.get(
                q.get("origin", ""), "fallback question" if q.get("origin") else "")
            _html('<div class="q"><div class="head"><div><div class="qid">%s · %s%s</div><div class="text">%s</div></div>'
                  '<span class="pill %s">%s</span></div><div class="ans">%s</div><div class="meta">%d searches · '
                  '%d of %d results relevant · sources %s</div></div>'
                  % (E(q["id"]), E(q.get("topic", "").upper()), (" · " + E(origin)) if origin else "",
                     E(q.get("question", "")), cls, name,
                     E(short(q.get("answer") or q.get("unknown") or "No usable evidence found.", 320)), len(searches),
                     sum(s.get("relevant") or 0 for s in searches), sum(s.get("results") or 0 for s in searches),
                     _sources(ids, sources) or "none"))
    with t_exp:
        for i, x in enumerate(syn.get("experiments") or [], 1):
            _html('<div class="exp"><div class="eyebrow">Experiment %d · tests %s</div><div class="text"><b>%s</b></div>'
                  '<div class="grid"><div><b>Pass if</b>%s</div><div><b>Cost and time</b>%s · %s</div>'
                  '<div><b>Next step</b>%s</div></div></div>'
                  % (i, E(x.get("hypothesis_id", "")), E(x.get("method", "")), E(x.get("threshold", "")),
                     E(x.get("cost", "")), E(x.get("duration", "")), E(x.get("next") or x.get("success", ""))))
        if path is not None and syn.get("experiments"):
            st.write("")
            _html('<div class="eyebrow">Ran an experiment? Record the result</div>')
            st.caption("Each result becomes first-hand evidence on that assumption, labelled as founder-reported. "
                       "The recommendation is recomputed by the same rules.")
            picks = {}
            for x in syn["experiments"]:
                hid = x.get("hypothesis_id", "")
                c1, c2 = st.columns([1, 3])
                outcome = c1.radio(hid, ["Not run", "Passed", "Failed"], horizontal=False, key="res-" + stem + hid)
                note = c2.text_input("What you saw (%s)" % short(x.get("threshold", ""), 70), key="note-" + stem + hid)
                if outcome != "Not run":
                    picks[hid] = {"outcome": "pass" if outcome == "Passed" else "fail", "note": note}
            if st.button("Update the recommendation", disabled=not picks, key="upd-" + stem):
                out = founder.update(path, picks)
                st.success("Recommendation: %s → %s" % (out["verdict_before"], out["verdict_after"]))
                st.rerun()
        for r in data.get("founder_results") or []:
            st.caption("Founder result %s · %s: %s (%s)" % (r["date"], r["hypothesis"], r["outcome"], r["note"]))
    with t_agent:
        ag = (data.get("v4") or {}).get("agentic") or {}
        if not ag:
            st.info("This run was made before the agentic layer existed.")
        else:
            plain_status = {"supported": "backed by its source", "partially_supported": "partly backed by its source",
                            "explicit_assumption": "stated as an estimate", "unsupported": "not backed",
                            "contradicted": "contradicted by its source"}
            hyp = {h["id"]: h["statement"].replace("We believe that ", "").rstrip(".") for h in brief.get("hypotheses", [])}
            qsd = model["questions"]
            steps = [e for e in ag.get("decisions", []) if e.get("asked") not in (None, "final")]
            if steps:
                _html('<div class="eyebrow">The order the questions were asked</div>')
                st.caption("Code asks first the question whose answer could change the recommendation most, and "
                           "re-ranks after every answer.")
                st.dataframe([{"#": e["step"], "Question": short((qsd.get(e["asked"]) or {}).get("question", e["asked"]), 110),
                               "Tests the assumption that": short("; ".join(hyp.get(h, h) for h in (
                                   qsd.get(e["asked"]) or {}).get("hypotheses", [])[:1]), 90)} for e in steps],
                             hide_index=True, use_container_width=True)
            for sid in ag.get("skeptic", []):
                q = qsd.get(sid) or {}
                _html('<div class="eyebrow">Skeptic: looking for evidence against</div>')
                claim = q.get("question", "").replace("What evidence suggests this is NOT true: ", "").rstrip(". ")
                st.markdown("**Is there evidence against this: %s?**" % short(claim[:1].lower() + claim[1:], 150))
                for f in q.get("findings") or []:
                    if f.get("role") == "finding":
                        st.caption("%s (%s)" % (short(f.get("text", ""), 200), plain_status.get(f.get("status"), f.get("status"))))
            ver = ag.get("verification") or {}
            if ver.get("checked"):
                _html('<div class="eyebrow">Judges: a second reading of the key claims</div>')
                ok = all(j.get("control") in ("passed", "none") for j in ver.get("judges", []))
                st.markdown("%d judge%s re-read the %d claim%s behind the recommendation%s. %s" % (
                    len(ver.get("judges", [])), "s" if len(ver.get("judges", [])) != 1 else "", ver["checked"],
                    "s" if ver["checked"] != 1 else "", (" and passed their hidden test" if ok else ""),
                    ("They changed %d." % len(ver.get("changes", []))) if ver.get("changes") else "They agreed with all of them."))
                for ch in ver.get("changes", []):
                    st.caption("Changed: %s" % short(ch.get("text", ""), 180))
            for qid, c in (ag.get("consistency") or {}).items():
                st.caption("\u201C%s\u201D was asked %d times; %d finding(s) the answers agreed on were kept." % (
                    short((qsd.get(qid) or {}).get("question", qid), 80), c["samples"], c["kept"]))
    with t_memo:
        d1, d2, d3 = st.columns(3)
        d1.download_button("Decision memo (.md)", memo, file_name=stem + "-memo.md", use_container_width=True)
        d2.download_button("Evidence appendix (.md)", appendix, file_name=stem + "-appendix.md", use_container_width=True)
        full = dict(data, report_schema=model["schema"], report=model)
        d3.download_button("All data (.json)", json.dumps(full, indent=2, default=str), file_name=stem + ".json",
                           use_container_width=True)
        st.markdown(_plain_dollars(memo))
        with st.expander("Evidence appendix"):
            st.markdown(_plain_dollars(appendix))
    with t_diag:
        st.caption("For debugging the workflow. These numbers describe the research process, not the business.")
        st.json((data.get("scorecard") or {}).get("execution") or {})
        with st.expander("Question repairs"):
            st.json(model.get("repairs", []))
        with st.expander("Raw data"):
            st.json(data)


@st.cache_data(show_spinner=False)
def _saved_label(path: str, mtime: float) -> str:
    try:
        data = json.loads(Path(path).read_text())
        return "%s · %s" % (short(data.get("idea", Path(path).stem), 48), str(data.get("created", ""))[:10])
    except (OSError, ValueError):
        return Path(path).name


with st.sidebar:
    _html('<div class="brand"><div class="mark">◆</div><div><div class="name">AI Startup Co-Founder</div>'
          '<div class="sub">Evidence-checked idea research</div></div></div>')
    defaults = Config.from_env()
    saved = sorted([p for p in defaults.output_dir.glob("*.json") if not p.name.endswith("-regenerated.json")]
                   if defaults.output_dir.exists() else [], reverse=True)
    names = {p.name: _saved_label(str(p), p.stat().st_mtime) for p in saved}
    choice = st.selectbox("Saved reports", ["(new idea)"] + list(names), format_func=lambda n: names.get(n, n))
    with st.expander("Model settings"):
        mock = st.checkbox("Placeholder model (no model server needed)", value=defaults.backend == "mock")
        offline = st.checkbox("Offline (no web search)", value=defaults.offline)
        model = st.text_input("Model", defaults.model)
        base_url = st.text_input("Model server URL", defaults.base_url)
        if any(h in base_url for h in ("localhost", "127.0.0.1")):
            st.caption("Runs on this computer: the idea and every model answer stay here; only web searches go out.")
        if defaults.run_minutes:
            st.caption("Time budget: up to %d minutes. Up to %d question repairs."
                       % (defaults.run_minutes, defaults.question_repairs))
    st.caption("Runs on an open model through Ollama, with free web search. Every claim links to its source.")

if choice != "(new idea)":
    path = defaults.output_dir / choice
    try:
        show(json.loads(path.read_text()), path.stem, path)
    except (OSError, ValueError) as exc:
        st.error("Could not open %s: %s" % (choice, exc))
    st.stop()

_html('<div class="hero"><div class="eyebrow">New idea</div><h1>Test a startup idea before you build it</h1>'
      '<p>Describe the idea in a sentence. The co-founder researches it on the open web, checks every finding against '
      'its source, and writes a short decision memo with the cheapest experiments to run first.</p></div>')
idea = st.text_area("Your idea", height=110, label_visibility="collapsed",
                    placeholder="e.g. A subscription service that matches small restaurants with local farms for weekly produce")
answers = {}
if len(idea.strip()) >= 8:
    asks = founder.clarifying_questions(idea)
    if asks:
        with st.expander("A few quick questions that sharpen the research (optional)", expanded=True):
            for a in asks:
                answers[a["field"]] = st.text_input(a["question"], key="clarify-" + a["field"], help=a["why"])
go = st.button("Research this idea", type="primary", disabled=len(idea.strip()) < 8)
idea = founder.with_answers(idea, answers)

last = st.session_state.get("last_run")
if not go and last and last.get("idea") == idea and Path(last["path"]).exists():
    # Streamlit re-runs the script on every click: keep showing the run that just finished (its tabs and the
    # experiment-results form need it) until the founder edits the idea or starts another run.
    show(json.loads(Path(last["path"]).read_text()), last["stem"], Path(last["path"]))
    st.stop()

if not go:
    st.write("")
    cols = st.columns(3, gap="medium")
    for col, (n, title, text) in zip(cols, [
            ("1", "Research", "A planner model writes about a dozen questions for your idea: the problem, current "
                              "workarounds, paying, local market, channels, risks. Code asks first whichever could "
                              "change the verdict."),
            ("2", "Check", "Each finding must be on topic, local, backed by its cited passage and by more than the "
                           "vendor's own pages. Every number in the memo is traced to its data."),
            ("3", "Decide", "Code works out lean costs and break-even, gives a conditional recommendation and two or "
                            "three experiments with pass/fail thresholds.")]):
        col.markdown('<div class="card tint"><span class="step-n">%s</span><h4>%s</h4><p>%s</p></div>'
                     % (n, title, text), unsafe_allow_html=True)
    st.stop()

config = Config.from_env(backend="mock" if mock else "openai", offline=offline, model=model, base_url=base_url)
events: "queue.Queue[dict]" = queue.Queue()
box = {}
started = time.monotonic()


def work():
    try:
        box["result"] = Pipeline(config, on_event=events.put).run(idea)
        # Save the memo, appendix and data even if the browser disconnects before displaying them.
        try:
            config.output_dir.mkdir(parents=True, exist_ok=True)
            stem = "assessment-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            data = box["result"].to_dict()
            memo_text, appendix_text = render(data["report"], data)
            (config.output_dir / (stem + ".md")).write_text(memo_text)
            (config.output_dir / (stem + "-appendix.md")).write_text(appendix_text)
            (config.output_dir / (stem + ".json")).write_text(json.dumps(data, indent=2, default=str))
            box["saved"], box["stem"] = str(config.output_dir / (stem + ".md")), stem
        except OSError as exc:
            box["save_error"] = str(exc)
    except Exception as exc:  # surfaced in the UI below
        box["error"] = exc


thread = threading.Thread(target=work, daemon=True)
thread.start()
log = st.status("Researching your idea...", expanded=True)
elapsed = st.empty()
now_doing = st.empty()
last_tick = -1
while thread.is_alive() or not events.empty():
    seconds = int(time.monotonic() - started)
    if seconds // 5 != last_tick:
        last_tick = seconds // 5
        elapsed.caption("Elapsed: %d min %02d sec%s" % (seconds // 60, seconds % 60,
                        " · Budget: up to %d minutes" % config.run_minutes if config.run_minutes else ""))
    try:
        e = events.get(timeout=0.3)
        if e.get("status") not in ("searching", "reading"):
            log.write(describe_event(e))
        now_doing.info("Now: **%s** is %s%s" % (e.get("agent", e["stage"]), e.get("phase") or e["status"],
                                                  (" — " + str(e.get("detail"))[:120]) if e.get("detail") else ""))
    except queue.Empty:
        pass

if "error" in box:
    log.update(label="Failed", state="error")
    st.error(str(box["error"]))
else:
    log.update(label="Done", state="complete", expanded=False)
    now_doing.empty()
    if box.get("saved"):
        st.caption("Saved in the outputs folder: %s (+ -appendix.md and .json)" % box["saved"])
    if box.get("save_error"):
        st.warning("Automatic saving failed; use the download buttons. " + box["save_error"])
    if box.get("stem"):
        st.session_state["last_run"] = {"idea": idea, "stem": box["stem"],
                                        "path": str(config.output_dir / (box["stem"] + ".json"))}
    show(box["result"].to_dict(), box.get("stem", "assessment"),
         config.output_dir / (box["stem"] + ".json") if box.get("stem") else None)
