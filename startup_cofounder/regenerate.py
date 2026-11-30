"""Re-render a saved assessment JSON WITHOUT new research.

    python -m startup_cofounder.regenerate outputs/assessment-20261106-140151-696771.json
    python -m startup_cofounder.regenerate --with-model outputs/<file>.json  # local model reads the saved evidence

For runs saved without question data, the question-driven agents are re-run over the SAVED sources only: no web searches and no model
calls. Each research question gets the most relevant verbatim passages ("evidence located, not analysed"); the
economics, cross-section synthesis, verdict and experiments are computed deterministically.

--with-model additionally lets the configured local model (LLM_MODEL / LLM_BASE_URL, e.g. Ollama) interpret the same
saved evidence: about one small call per research question (10-12 calls), sequential. No web access.

Writes next to the input: <stem>-regenerated.md, <stem>-regenerated-appendix.md,
<stem>-regenerated.json. The original files are left
untouched.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .render import model_for, render


def regenerate(path: Path, out_dir: Path = None, extract_fn=None) -> dict:
    d = json.loads(Path(path).read_text())
    model = model_for(d, extract_fn=extract_fn)
    memo_text, appendix_text = render(model, d)
    out_dir = Path(out_dir or Path(path).parent)
    stem = Path(path).stem
    paths = {"memo": out_dir / (stem + "-regenerated.md"), "appendix": out_dir / (stem + "-regenerated-appendix.md"),
             "json": out_dir / (stem + "-regenerated.json")}
    paths["memo"].write_text(memo_text)
    paths["appendix"].write_text(appendix_text)
    data = dict(d)
    data["report_schema"] = model["schema"]
    data["report"] = model
    paths["json"].write_text(json.dumps(data, indent=2, default=str))
    return {k: str(v) for k, v in paths.items()}


def _local_extractor():
    from .config import Config
    from .extract import Extractor
    from .llm import build_llm
    cfg = Config.from_env()
    ex = Extractor(build_llm(cfg, fast=True))
    print("Using local model %s at %s (saved evidence only; no web access)" % (cfg.fast_model or cfg.model,
                                                                              cfg.base_url), file=sys.stderr)
    return lambda system, user, schema: ex.run("analyst", system, user, schema)


def main(argv=None) -> int:
    argv = list(argv if argv is not None else sys.argv[1:])
    extract_fn = _local_extractor() if "--with-model" in argv else None
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__, file=sys.stderr)
        return 2
    for p in files:
        for kind, out in regenerate(Path(p), extract_fn=extract_fn).items():
            print("%-8s %s" % (kind, out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
