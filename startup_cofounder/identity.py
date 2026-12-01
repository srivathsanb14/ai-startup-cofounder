"""Competitor identity: a name is not an identity.

A competitor is identified by (name, official domain, what it is, who it is for). Verification needs *positive*
evidence: at least one retrieved source in which the name appears together with the product category (anchor terms of
the research frame). Missing identity or relevance evidence yields "unresolved", never automatic approval.

Relation to the founder's product:
    direct      same need, same customer
    substitute  different product the same customer uses for the same need (forums, groups, generic tools)
    adjacent    same category and customer, different need (e.g. a logbook app for the same climbers)
    irrelevant  a different company or category that merely shares the name
    unresolved  not enough evidence to tell
"""
from __future__ import annotations

import re
from typing import Dict, Iterable, List, Sequence
from urllib.parse import urlparse

DIGITAL = re.compile(r"\b(apps?|platform|website|web ?site|online|software|saas|mobile|ios|android|tool|service "
                     r"that|network|community app|marketplace|finder)\b", re.I)
_PLACE = r"(gym|studio|caf[eé]|restaurant|shop|store|venue|cent(?:er|re)|club|bar|hotel|clinic|facility|boulders)"
VENUE_NAME = re.compile(r"\b%ss?\b" % _PLACE, re.I)  # "ASCEND Climbing Gym", "Iron City Boulders"
VENUE_SELF = re.compile(r"\b(is|are|operates|runs|offers) (an? |the )?([\w-]+ ){0,3}%ss?\b" % _PLACE, re.I)
RELATIONS = ("direct", "substitute", "adjacent", "irrelevant", "unresolved")
COUNTED = ("direct", "substitute", "adjacent")
AGGREGATORS = ("wikipedia.org", "news.google.com", "tripadvisor.", "indeed.com", "capterra.", "g2.com", "reddit.com",
               "youtube.com", "facebook.com", "linkedin.com", "crunchbase.com", "apps.apple.com", "play.google.com",
               "medium.com", "trustpilot.", "glassdoor.", "yelp.com", "amazon.", "ycombinator.com")


SUFFIXES = r"\b(inc|llc|ltd|corp|corporation|co|company|gmbh|plc|the|\(mock\))\b\.?"
# Words that mark an article title or sentence rather than a company or product name.
_TITLE_WORDS = {"best", "top", "guide", "review", "reviews", "alternatives", "alternative", "versus", "vs", "how", "why",
                "what", "are", "is", "was", "good", "actually", "apps", "list", "compared", "comparison", "ranked",
                "your", "you", "our", "this", "that", "news", "market", "industry", "report", "pricing"}


def _clean_name(name: str) -> str:
    return re.sub(r"\s+", " ", re.sub(SUFFIXES, " ", str(name).lower())).strip(" .,-")


def valid_company_name(name: str) -> bool:
    """False for evidence ids, sentences and article titles that a model sometimes returns as a 'name'."""
    name = (name or "").strip()
    if not name or len(name) > 40 or re.fullmatch(r"\[?E\d+\]?", name, flags=re.I):
        return False
    name = re.sub(r",\s*(inc|llc|ltd|corp|co|gmbh|plc)\.?$", "", name, flags=re.I)  # "Zoom Video, Inc."
    if re.search(r"\b(19|20)\d\d\b|[?!:;]|,", name):
        return False
    words = re.findall(r"[A-Za-z0-9&'.\-]+", name)
    if not words or len(words) > 4:
        return False
    return not any(w.lower().strip(".-'") in _TITLE_WORDS for w in words)


def name_seen(name: str, corpus: str) -> bool:
    """True if a plausible company/product name (or its distinctive first word) appears in collected evidence."""
    clean = _clean_name(name)
    if not clean or not corpus or not valid_company_name(name):
        return False
    if clean in corpus:
        return True
    first = clean.split()[0]
    return len(first) >= 4 and re.search(r"\b%s\b" % re.escape(first), corpus) is not None


def mentions_product(text: str, products: Iterable[str]) -> List[str]:
    """Product names (from the verified list) that appear as whole words in the text."""
    low = " %s " % (text or "").lower()
    hits = []
    for p in products:
        name = str(p or "").strip()
        if len(name) < 3:
            continue
        if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(name.lower()), low):
            hits.append(name)
    return hits


def name_token(name: str) -> str:
    clean = _clean_name(name)
    return clean.split()[0] if clean else ""


def _mentions(name: str, text: str, avoid=()) -> bool:
    """Full name, or its distinctive first word. A first word that is an ordinary category word ("Climbing" in
    "Climbing Place") is not distinctive: it would match every page about the category."""
    clean = _clean_name(name)
    if not clean:
        return False
    low = text.lower()
    if clean in low:
        return True
    first = clean.split()[0]
    from .relevance import GENERIC, stem
    if len(clean.split()) > 1 and (stem(first) in avoid or first in GENERIC):
        return False
    return len(first) >= 4 and re.search(r"\b%s\b" % re.escape(first), low) is not None


def domain_of(url: str) -> str:
    try:
        host = (urlparse(url or "").hostname or "").lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def identity_sources(name: str, ids: Sequence[str], ledger, book) -> List[str]:
    """Sources that mention the name AND the product category (positive evidence of competitive relevance)."""
    out = []
    for sid in ids:
        src = ledger.get(sid)
        if src is None:
            continue
        text = src.text + " " + src.url
        avoid = book.frame.core | book.frame.context | book.frame.need | book.frame.anchors
        if _mentions(name, text, avoid) and book.of(src).label != "irrelevant":
            out.append(sid)
    return out


def official_domain(name: str, sources: Sequence, claimed_url: str = "") -> str:
    """Domain whose host contains the name token, from identity-confirming sources (or the claimed URL if it is one)."""
    token = re.sub(r"[^a-z0-9]", "", name_token(name))
    if len(token) < 3:
        return ""
    candidates = [domain_of(s.url) for s in sources] + [domain_of(claimed_url)]
    for host in candidates:
        if host and token in host.replace("-", "") and not any(a in host for a in AGGREGATORS):
            return host
    return ""


def classify(profile: dict, name: str, ledger, book, ids: Sequence[str]) -> dict:
    """Attach identity fields and a relation that requires positive evidence.

    The model's stated relation is accepted only when the code finds name+category co-occurrence and the profile
    description itself is about the category; otherwise the relation is downgraded to unresolved/irrelevant.
    """
    frame = book.frame
    support = identity_sources(name, ids, ledger, book)
    srcs = [ledger.get(i) for i in support]
    description = str(profile.get("description") or "")
    desc_on_topic = bool(frame.anchors & _terms(description))
    claimed = str(profile.get("relation") or "").strip().lower()
    if claimed not in RELATIONS:
        claimed = "unresolved"
    if profile.get("is_competitor") is False and claimed in COUNTED:
        claimed = "irrelevant"
    reasons = []
    from .relevance import GENERIC
    name_terms = _terms(name)
    if not valid_company_name(name):
        relation, reasons = "irrelevant", ["not a company or product name"]
    elif name_terms and name_terms <= (frame.core | frame.context | frame.geo_terms | {_t for _t in _terms(" ".join(GENERIC))}):
        relation, reasons = "unresolved", ["name consists only of category words, so co-occurrence proves nothing"]
        support = []
    elif not support:
        relation = "irrelevant" if any(_mentions(name, s.text) for s in (ledger.get(i) for i in ids) if s) else "unresolved"
        reasons.append("no retrieved source mentions %s together with the product category" % name)
    elif not desc_on_topic:
        relation = "unresolved" if claimed in COUNTED else claimed
        reasons.append("profile description does not describe a product in this category")
    elif claimed == "unresolved":
        relation = "unresolved"
        reasons.append("relation to the founder's product was not stated")
    else:
        relation = claimed
        reasons.append("name co-occurs with category terms in %d source(s)" % len(support))
    # Same customer need => direct, whatever the model called it (e.g. a partner-finding app is not "adjacent"
    # to a partner-finding app). Needs positive evidence: identity sources, on-topic description, need words.
    need_text = description + " " + str(profile.get("intended_customer") or "")
    need_hit = sorted(frame.need & _terms(need_text))
    if support and desc_on_topic and need_hit and relation in ("adjacent", "substitute", "unresolved"):
        from .relevance import stem
        words = sorted({w for w in re.findall(r"[A-Za-z][A-Za-z-]+", need_text) if stem(w) in frame.need})
        reasons.append("reclassified %s -> direct by code: its description addresses the same need (\"%s\")"
                       % (relation, ", ".join(words[:3]).lower()))
        relation = "direct"
    # The description is the model's; it counts only if the identity sources back it up. A made-up description
    # ("a climbing partner app") attached to a name found on a software-listing page is not an identity.
    if relation in COUNTED and support:
        body = " ".join(s.text for s in srcs if s)
        words = _terms(description) - _terms(" ".join(GENERIC)) - _terms(name)
        grounded = len(words & _terms(body)) / len(words) if words else 1.0
        listing_only = len(support) < 2 and all(any(a in domain_of(s.url) for a in AGGREGATORS) for s in srcs if s)
        if grounded < 0.3 or listing_only:
            relation = "unresolved"
            reasons.append("only a listing page names it" if listing_only else
                           "its description is not backed by its sources (%.0f%% of its words appear there)"
                           % (100 * grounded))
    # Same customers is not the same product: a climbing gym serves climbers but does not compete with an app.
    # The model judges what kind of thing the candidate is and whether it is the founder's kind of product, with a
    # quote; code accepts the judgement only if the quote appears in the identity sources. Without a usable judgement
    # a narrow fallback applies: a self-described venue cannot be a direct competitor of a software product.
    if relation == "direct":
        same = str(profile.get("same_kind") or "").strip().lower()
        quote = str(profile.get("kind_quote") or "")
        body = " ".join(s.text for s in srcs if s)
        qt = _terms(quote)
        grounded_quote = len(qt) >= 2 and len(qt & _terms(body)) / len(qt) >= 0.8
        if same == "no" and grounded_quote:
            relation = "adjacent"
            reasons.append("model: not the same kind of product (%s: \"%s\")" % (
                str(profile.get("kind") or "other")[:40], quote[:80]))
        elif same != "yes" or not grounded_quote:
            seen = "%s %s" % (name, description)
            # a venue in the name ("ASCEND Climbing Gym") outweighs a description that calls it an app, which is
            # usually the founder's idea copied onto the candidate
            venue = VENUE_NAME.search(name) or (VENUE_SELF.search(description) and not DIGITAL.search(seen))
            if DIGITAL.search("%s %s" % (frame.category, frame.idea)) and venue:
                relation = "adjacent"
                reasons.append("not the same kind of product: the founder builds software, this is a venue or "
                               "physical business (fallback rule)")
    domain = official_domain(name, srcs, str(profile.get("url") or ""))
    out = dict(profile)
    out.update({
        "name": name, "relation": relation, "official_domain": domain,
        "intended_customer": str(profile.get("intended_customer") or ""),
        "identity_source_ids": support, "identity_note": "; ".join(reasons),
        "verified": relation in COUNTED and bool(support),
    })
    if domain:
        out["url"] = out.get("url") if domain_of(out.get("url", "")) == domain else "https://" + domain
    elif out.get("url") and domain_of(out["url"]) not in {domain_of(s.url) for s in srcs}:
        out["url"] = ""  # a URL the evidence does not show is not kept
    return out


def _terms(text: str):
    from .relevance import terms
    return terms(text)


def identity_key(c: dict) -> str:
    """Two profiles are the same entity only with the same official domain. Without a domain they stay separate."""
    domain = c.get("official_domain") or ""
    return ("domain:" + domain) if domain else ("name:%s|%s" % (_clean_name(c.get("name", "")), id(c)))


def merge(existing: Sequence[dict], new: Sequence[dict]) -> List[dict]:
    """Union by identity (domain), never by name alone. Same-name entities with different/unknown domains are kept
    apart and flagged so a reader can see the ambiguity."""
    out: List[dict] = []
    keys: Dict[str, dict] = {}
    for c in list(existing) + list(new):
        key = identity_key(c)
        if key in keys:
            continue
        keys[key] = c
        out.append(c)
    by_name: Dict[str, List[dict]] = {}
    for c in out:
        by_name.setdefault(_clean_name(c.get("name", "")), []).append(c)
    for group in by_name.values():
        if len(group) > 1:
            for c in group:
                c["identity_note"] = (c.get("identity_note", "") + "; same name as another profiled entity with a "
                                      "different or unknown domain (not merged)").strip("; ")
    rank = {"direct": 0, "substitute": 1, "adjacent": 2, "unresolved": 3, "irrelevant": 4}
    out.sort(key=lambda c: (rank.get(c.get("relation"), 3), not c.get("verified")))
    return out


def profile_queries(name: str, frame) -> List[tuple]:
    """Follow-up searches keep the category (and domain, once known) in the query, so 'KAYA' does not drift to hotels."""
    ctx = " ".join(sorted(frame.anchors))
    return [("web_search", '"%s" %s app' % (name, ctx)), ("web_search", "%s %s pricing" % (name, ctx)),
            ("web_search", "%s %s reviews" % (name, ctx))]
