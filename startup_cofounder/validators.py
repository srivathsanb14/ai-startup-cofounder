"""Validation layers. All deterministic, no model calls, usable on live and saved runs.

1. Source credibility and independence: who is speaking (vendor about itself, app store, press, forum, reference,
   statistics aggregator, government/academic) and how many independent websites agree.
2. Recency: statistics resting only on old sources are flagged.
3. Publication gate: every number printed in the memo must trace to the validated report data.

Layers 1-2 only ever DOWNGRADE a claim's status; they never upgrade it.
"""
from __future__ import annotations

import re
from datetime import date
from typing import Dict, Iterable, List, Optional
from urllib.parse import urlparse

from .text import money

SOURCE_TYPES = ("government_academic", "research_firm", "company_data", "news_editorial", "reference",
                "official_vendor", "app_store", "forum_community", "stats_aggregator", "blog_other")
CREDIBILITY = {"government_academic": "high", "research_firm": "medium", "company_data": "medium",
               "news_editorial": "medium", "reference": "medium", "official_vendor": "self", "app_store": "self",
               "forum_community": "user_voice", "stats_aggregator": "low", "blog_other": "low"}
APP_STORES = ("apps.apple.com", "play.google.com", "appbrain.com", "apkpure.com", "apkmirror.com", "appadvice.com",
              "producthunt.com")
FORUMS = ("reddit.com", "facebook.com", "meetup.com", "quora.com", "discord", "mountainproject.com", "forum",
          "groups.", "community.", "stackexchange.com", "news.ycombinator.com", "ycombinator.com")
REFERENCE = ("wikipedia.org", "britannica.com", "wiktionary.org")
RESEARCH = ("ibisworld.com", "statista.com", "grandviewresearch.com", "mordorintelligence.com", "alliedmarketresearch.com",
            "fortunebusinessinsights.com", "marketsandmarkets.com", "precedenceresearch.com", "gartner.com",
            "mckinsey.com", "pewresearch.org", "nielsen.com")
# Free / freemium company databases for private-company financials (funding, headcount, salaries).
COMPANY_DATA = ("crunchbase.com", "glassdoor.com", "levels.fyi", "wellfound.com", "angel.co", "pitchbook.com",
                "tracxn.com", "dealroom.co", "opencorporates.com")
NEWS = ("news.google.com", "nytimes.com", "wsj.com", "washingtonpost.com", "reuters.com", "apnews.com", "bbc.",
        "theguardian.com", "forbes.com", "techcrunch.com", "theverge.com", "cnbc.com", "bloomberg.com",
        "post-gazette.com", "triblive.com", "wesa.fm", "npr.org", "outsideonline.com", "climbing.com", "gripped.com",
        "ukclimbing.com", "self.com", "nbcnews.com", "cbsnews.com")
# Sites that mass-produce "statistics" or "pricing" pages without primary data (pattern-based, not a blocklist).
AGGREGATOR_RX = re.compile(r"(stat(istic)?s?|metrics|pricing|cost|compare|tiers|bench|rank|zipdo|gitnux|"
                           r"worldmetrics|enterpriseappstoday|demandsage|businessofapps)", re.I)
AGGREGATOR_TITLE_RX = re.compile(r"\b(\d+\+? )?(statistics|stats|facts|figures)\b.*\b(20\d\d)\b|\bpricing 20\d\d\b|"
                                 r"\breal costs?\b|\bwhat others paid\b|\bmarket report\b", re.I)
GOV_RX = re.compile(r"\.(gov|mil|edu|ac\.[a-z]{2}|int)$|\.gov\.[a-z]{2}$|\.edu\.[a-z]{2}$")
_YEAR = re.compile(r"\b(19[89]\d|20[0-4]\d)\b")
_NUM = re.compile(r"\d[\d,]*\.?\d*")


COMMON_FIRST_WORDS = {"online", "local", "smart", "social", "daily", "great", "super", "happy", "global", "world",
                      "urban", "first", "best", "simple", "quick", "community", "indoor", "outdoor", "mobile", "digital",
                      "the", "open", "free", "united", "national", "american", "city", "metro"}


def host(url: str) -> str:
    try:
        h = (urlparse(url or "").hostname or "").lower()
    except ValueError:
        return ""
    return h[4:] if h.startswith("www.") else h


def vendor_domains(competitors: Iterable[dict]) -> Dict[str, str]:
    """domain/name-token -> competitor name, for recognising a company's own website."""
    out = {}
    for c in competitors or []:
        if not isinstance(c, dict) or not c.get("name"):
            continue
        if c.get("official_domain"):
            out[c["official_domain"]] = c["name"]
        token = re.sub(r"[^a-z0-9]", "", str(c["name"]).lower())
        if len(token) >= 5:
            out["token:" + token] = c["name"]
        first = re.sub(r"[^a-z0-9]", "", str(c["name"]).lower().split()[0]) if str(c["name"]).split() else ""
        # a first word like "Climbing" (from "Climbing Buddy") would turn every climbing blog into a vendor site
        if len(first) >= 5 and not first.endswith("ing") and first not in COMMON_FIRST_WORDS:
            out["token:" + first] = c["name"]
    return out


def classify_source(src: dict, vendors: Dict[str, str]) -> str:
    h = host(src.get("url", ""))
    title = str(src.get("title", ""))
    if not h:
        return "blog_other"
    if GOV_RX.search(h):
        return "government_academic"
    if any(h == a or h.endswith("." + a) or a in h for a in APP_STORES):
        return "app_store"
    if any(f in h for f in FORUMS):
        return "forum_community"
    if any(r in h for r in REFERENCE):
        return "reference"
    if any(r in h for r in RESEARCH):
        return "research_firm"
    if any(h == c or h.endswith("." + c) or c in h for c in COMPANY_DATA):
        return "company_data"
    if any(n in h for n in NEWS):
        return "news_editorial"
    bare = h.replace("-", "").replace(".", "")
    for key, _ in vendors.items():
        if (key.startswith("token:") and key[6:] in bare) or (not key.startswith("token:") and (h == key or
                                                                                                h.endswith("." + key))):
            return "official_vendor"
    if AGGREGATOR_RX.search(h.split(".")[0]) or AGGREGATOR_TITLE_RX.search(title):
        return "stats_aggregator"
    return "blog_other"


def assess_claim(claim: dict, sources: Dict[str, dict], vendors: Dict[str, str],
                 today_year: Optional[int] = None) -> dict:
    """Credibility, independence and recency of one claim's support. Returns a dict of findings and the
    (possibly downgraded) status. Never upgrades."""
    today_year = today_year or date.today().year
    ids = [i for i in claim.get("source_ids") or [] if i in sources]
    types = {i: classify_source(sources[i], vendors) for i in ids}
    domains = {host(sources[i].get("url", "")) for i in ids}
    independent = {host(sources[i].get("url", "")) for i in ids if types[i] not in ("official_vendor", "app_store")}
    flags: List[str] = []
    status = claim.get("status")
    has_number = bool(re.search(r"\d", re.sub(_YEAR, "", claim.get("text", ""))))
    supported = status in ("supported", "partially_supported")
    if supported and ids:
        kinds = set(types.values())
        if kinds <= {"official_vendor", "app_store"}:
            flags.append("vendor's own claim: no independent source")
        if has_number and kinds <= {"stats_aggregator", "blog_other"}:
            flags.append("statistic only from low-credibility pages (aggregators/blogs)")
            if status == "supported":
                status = "partially_supported"
        if has_number and kinds <= {"forum_community"}:
            flags.append("figure only from forum posts")
            if status == "supported":
                status = "partially_supported"
        if len(domains) == 1 and claim.get("section") in ("market", "customer", "financial"):
            flags.append("single website")
        years = [int(y) for i in ids for y in _YEAR.findall(sources[i].get("snippet", "") + " " +
                                                             sources[i].get("title", ""))]
        if has_number and years and max(years) < today_year - 5:
            flags.append("dated: newest year in the source is %d" % max(years))
            if status == "supported":
                status = "partially_supported"
    credibility = "none"
    if ids:
        levels = [CREDIBILITY[t] for t in types.values()]
        credibility = ("high" if "high" in levels else "medium" if "medium" in levels else
                       "user_voice" if "user_voice" in levels else "self" if "self" in levels else "low")
    return {"source_types": sorted(set(types.values())), "domains": len(domains),
            "independent_domains": len(independent), "credibility": credibility, "flags": flags,
            "status_after": status, "downgraded": status != claim.get("status")}


# ---------------------------------------------------------------- publication gate
_MEMO_NUM = re.compile(r"(?<![\w.])\$?-?\d[\d,]*(?:\.\d+)?(?:[KMB]\b|%)?")


def _numbers_in(obj, acc: set) -> None:
    if isinstance(obj, dict):
        for v in obj.values():
            _numbers_in(v, acc)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _numbers_in(v, acc)
    elif isinstance(obj, bool) or obj is None:
        return
    elif isinstance(obj, (int, float)):
        for form in (obj, round(obj), round(obj, 1), round(obj, 2), obj * 100, round(obj * 100)):
            acc.add(_norm(str(form)))
        acc.add(_norm(money(obj)))
        acc.add(_norm("{:,.0f}".format(obj)))
        acc.add(_norm("%g" % obj))
    else:
        for tok in _MEMO_NUM.findall(str(obj)):
            acc.add(_norm(tok))


def _norm(tok: str) -> str:
    t = tok.replace(",", "").replace("$", "").replace("%", "").strip()
    if t.endswith(".0"):
        t = t[:-2]
    return t.lstrip("-")


def publication_gate(memo: str, model: dict) -> dict:
    """Every number in the memo's prose must appear in the validated model (or be a small structural integer such
    as a section number). Returns {"passed": bool, "untraced": [...], "checked": n}."""
    allowed: set = set()
    # narrative decision text is checked, not trusted; corrections and rejected claims are never a source of numbers
    trusted = {k: v for k, v in model.items() if k not in ("corrections", "claims", "rejected_claim_ids", "decision")}
    trusted["claims"] = [c for c in model.get("claims", []) if c.get("status") in ("supported", "partially_supported")]
    _numbers_in(trusted, allowed)  # numbers only found in rejected claims or correction notes are NOT traceable
    text = re.sub(r"\]\([^)]*\)", "]", memo)  # drop link targets
    untraced, checked = [], 0
    for line in text.splitlines():
        line = re.sub(r"^\s*(#+\s*\d+\.|\d+\.)\s", " ", line)  # heading and list numbering
        for tok in _MEMO_NUM.findall(line):
            n = _norm(tok)
            if not n or not re.search(r"\d", n):
                continue
            checked += 1
            base = re.sub(r"[KMB]$", "", n)
            try:
                small = float(base) <= 10 and "." not in base and not n.endswith(("K", "M", "B"))
            except ValueError:
                small = False
            if n in allowed or small:
                continue
            untraced.append(tok)
    return {"passed": not untraced, "untraced": sorted(set(untraced)), "checked": checked}
