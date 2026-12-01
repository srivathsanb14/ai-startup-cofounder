#!/usr/bin/env python3
"""Run the full pipeline once per model on the SAME web evidence and compare quality, cost and speed.

    .venv/bin/python scripts/compare_models.py                       # the models this machine has (local set)
    .venv/bin/python scripts/compare_models.py --models families     # Qwen, Llama, Mistral, Gemma, Granite, OLMo
    .venv/bin/python scripts/compare_models.py --models all --pull   # pull what is missing, then run everything
    .venv/bin/python scripts/compare_models.py --models llama3.1:8b mistral:7b --second-judge qwen2.5:14b-instruct
    .venv/bin/python scripts/compare_models.py --print-pull --models all   # just print the ollama pull commands
    .venv/bin/python scripts/compare_models.py --summarize outputs/a.json outputs/b.json   # score saved runs

Frozen evidence: the first model's searches and page reads fill the cache (.cache/), and the cache does not expire
during the comparison (CACHE_TTL_HOURS is raised), so every model reads exactly the same web results. Lessons are
off so no run learns from another. Models that are not pulled are skipped and listed.

Writes eval/model_comparison.json and eval/model_comparison.md (a table) unless --out says otherwise.
Model sets and sizes: startup_cofounder/models.py.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from startup_cofounder import models as catalog  # noqa: E402

IDEA = ("A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, "
        "availability, experience and discipline.")


def pulled(base_url: str) -> set:
    host = base_url.replace("/v1", "").rstrip("/")
    try:
        with urllib.request.urlopen(host + "/api/tags", timeout=5) as r:
            names = {m["name"] for m in json.loads(r.read().decode()).get("models", [])}
    except Exception:
        return set()
    return names | {n.replace(":latest", "") for n in names}


def summarize(d: dict) -> dict:
    """Quality, cost and agentic metrics of one saved run (the assessment JSON)."""
    from startup_cofounder import report
    m = report.build(d)  # rebuild with current rules so saved runs are scored alike
    qs = {k: v for k, v in m["questions"].items() if not k.startswith(("S-", "F-"))}
    syn = m["synthesis"]
    findings = [f for q in qs.values() for f in q.get("findings") or [] if f.get("role") == "finding"]
    usable = [f for f in findings if f.get("status") in ("supported", "partially_supported")]
    ri = d.get("run_info") or {}
    met = ri.get("metrics") or {}
    calls = [t for t in d.get("trace", []) if t.get("type") == "llm_call"]
    ag = (d.get("v4") or {}).get("agentic") or {}
    comps = (m.get("competition") or {}).get("rows") or []
    src = d.get("sources") or []
    cited = {i for f in usable for i in f.get("source_ids") or []}
    off = [s for s in src if s["id"] in cited and (s.get("relevance") or {}).get("label") == "irrelevant"]
    return {
        "model": (ri.get("models") or {}).get("fast") or (ri.get("models") or {}).get("main"),
        "verdict": syn["verdict"]["verdict"],
        "questions": len(qs),
        "answered_or_partial": sum(q["status"] in ("answered", "partial") for q in qs.values()),
        "usable_findings": len(usable),
        "independent_findings": sum((f.get("validation") or {}).get("independent_domains", 0) >= 1 for f in usable),
        "cited_off_topic": len(off),
        "levels": {h: v["level"] for h, v in syn["hypotheses"].items()},
        "direct_competitors": [r["name"] for r in comps if r.get("relation") == "direct"],
        "experiments": len(syn.get("experiments") or []),
        "model_calls": met.get("calls") or len(calls),
        "first_try_json": round(sum(1 for c in calls if c.get("attempt") == 1 and c.get("outcome") == "ok")
                                / max(1, len({(c.get("role"), id(c)) for c in calls if c.get("attempt") == 1})), 2),
        "tokens": met.get("total_tokens_api") or met.get("total_tokens_est"),
        "minutes": round((ri.get("elapsed_s") or 0) / 60, 1),
        "llm_share": met.get("llm_share_of_wall"),
        "skeptic_against": sum(1 for sid in ag.get("skeptic", []) for f in (m["questions"].get(sid) or {}).get(
            "findings") or [] if f.get("stance") == "contradicts" and f.get("status") in ("supported",
                                                                                            "partially_supported")),
        "judged": (ag.get("verification") or {}).get("checked", 0),
        "judge_changes": len((ag.get("verification") or {}).get("changes", [])),
        "sampled_dropped": sum(c.get("dropped", 0) for c in (ag.get("consistency") or {}).values()),
    }


def run_one(tag: str, idea: str, minutes: int, second_judge: str, out_dir: Path) -> dict:
    from startup_cofounder.config import Config
    from startup_cofounder.pipeline import Pipeline
    from startup_cofounder.render import model_for, render
    cfg = Config.from_env(model=tag, fast_model="", run_minutes=minutes, second_judge_model=second_judge or "",
                          lessons=False, resume=False)
    started = time.monotonic()
    d = Pipeline(cfg, on_event=lambda e: None).run(idea, fresh=True).to_dict()
    stem = "compare-" + tag.replace(":", "-").replace("/", "-")
    memo, appendix = render(model_for(d), d)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / (stem + ".md")).write_text(memo)
    (out_dir / (stem + "-appendix.md")).write_text(appendix)
    (out_dir / (stem + ".json")).write_text(json.dumps(d, indent=2, default=str))
    row = summarize(d)
    row.update(model=tag, wall_minutes=round((time.monotonic() - started) / 60, 1), file=str(out_dir / (stem + ".json")))
    return row


def table(rows) -> str:
    head = ("| Model | Size | Answered | Usable (independent) findings | Off-topic cited | Direct competitors | "
            "Verdict | Calls | Tokens | Minutes | First-try JSON |")
    out = [head, "|" + "---|" * 11]
    for r in rows:
        if r.get("error"):
            out.append("| %s | | error: %s |" % (r["model"], r["error"][:80]) + " |" * 8)
            continue
        info = catalog.info(r["model"])
        out.append("| %s | %s | %s of %s | %s (%s) | %s | %s | %s | %s | %s | %s | %s |" % (
            r["model"], ("%s B" % info["params_b"]) if info.get("params_b") else "?", r["answered_or_partial"],
            r["questions"], r["usable_findings"], r["independent_findings"], r["cited_off_topic"],
            ", ".join(r["direct_competitors"]) or "none", r["verdict"].replace("_", " "), r["model_calls"],
            r["tokens"], r.get("wall_minutes", r["minutes"]), r["first_try_json"]))
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--models", nargs="+", default=["local"],
                   help="tags or sets: %s" % ", ".join(catalog.SETS))
    p.add_argument("--idea", default=IDEA)
    p.add_argument("--minutes", type=int, default=60, help="time ceiling per run")
    p.add_argument("--second-judge", default=os.environ.get("SECOND_JUDGE_MODEL", ""),
                   help="model for the second judge in every run (e.g. qwen2.5:14b-instruct)")
    p.add_argument("--pull", action="store_true", help="ollama pull models that are missing before running")
    p.add_argument("--print-pull", action="store_true", help="print the pull commands and sizes, then exit")
    p.add_argument("--summarize", nargs="*", help="score saved run JSON files instead of running")
    p.add_argument("--out", default=str(ROOT / "eval" / "model_comparison"))
    p.add_argument("--base-url", default=os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1"))
    args = p.parse_args(argv)

    if args.summarize is not None:
        rows = [summarize(json.loads(Path(f).read_text())) for f in args.summarize]
        for r, f in zip(rows, args.summarize):
            r["file"] = f
        print(table(rows))
        print(json.dumps(rows, indent=1))
        return 0

    tags = catalog.resolve(args.models)
    if args.print_pull:
        total = 0.0
        for t in tags:
            i = catalog.info(t)
            total += i.get("download_gb") or 0
            print("ollama pull %-22s # %s %s, %s GB, %s" % (t, i["maker"], i["family"], i["download_gb"], i["licence"]))
        print("# total download: about %.0f GB" % total)
        return 0

    have = pulled(args.base_url)
    if not have:
        print("No Ollama server at %s (start it with `ollama serve`)." % args.base_url)
        return 2
    missing = [t for t in tags if t not in have]
    if missing and args.pull:
        for t in missing:
            print("pulling %s (%s GB)..." % (t, catalog.info(t)["download_gb"]))
            subprocess.run(["ollama", "pull", t], check=False)
        have = pulled(args.base_url)
        missing = [t for t in tags if t not in have]
    if args.second_judge and args.second_judge not in have:
        print("second judge %s is not pulled; running with one judge" % args.second_judge)
        args.second_judge = ""
    os.environ.setdefault("CACHE_TTL_HOURS", "720")  # freeze the evidence for the whole comparison
    os.environ["LESSONS"] = "0"
    rows = []
    for t in [t for t in tags if t in have]:
        print("running %s ..." % t, flush=True)
        try:
            rows.append(run_one(t, args.idea, args.minutes, args.second_judge, ROOT / "outputs" / "compare"))
        except Exception as exc:  # one model failing must not stop the comparison
            rows.append({"model": t, "error": str(exc)})
        print(table(rows[-1:]).splitlines()[-1], flush=True)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_text(json.dumps({"idea": args.idea, "skipped_not_pulled": missing, "rows": rows,
                                                    "second_judge": args.second_judge}, indent=1))
    md = ["# Model comparison on frozen evidence", "", "Idea: *%s*" % args.idea, "",
          "Same web evidence for every model (cached), lessons off, second judge: %s." % (args.second_judge or "none"),
          "", table(rows), ""]
    if missing:
        md += ["Not pulled, skipped: %s. Pull with `scripts/compare_models.py --print-pull --models %s`." % (
            ", ".join(missing), " ".join(missing)), ""]
    out.with_suffix(".md").write_text("\n".join(md))
    print("\n".join(md))
    return 0 if all("error" not in r for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
