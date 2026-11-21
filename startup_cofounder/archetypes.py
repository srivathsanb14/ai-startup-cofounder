"""Business-archetype splits: research and economics differ by how the idea makes money.

Ach feedback (check-in): research and financial modelling should not treat every idea as the same
subscription SaaS. Code classifies a coarse archetype from the founder's wording (never inventing a
model the founder did not imply) and question templates / financial heuristics branch on it.
"""
from __future__ import annotations

import re
from typing import Dict, List, Sequence, Tuple

# Coarse archetypes used for query splits and economics defaults.
ARCHETYPES = (
    "saas_subscription",   # recurring software / app subscription
    "marketplace",         # two-sided: connects buyers and sellers / supply and demand
    "consumer_app",        # freemium / IAP mobile or web consumer product
    "services",            # agency, consulting, managed service, staffing
    "hardware",            # physical product, device, kit
    "other",
)

# (archetype, pattern). First match wins; order matters (marketplace before generic saas).
_RULES: Sequence[Tuple[str, re.Pattern]] = (
    ("marketplace", re.compile(
        r"\b(marketplace|two[- ]sided|buyers? and sellers?|supply and demand|"
        r"connect(s|ing)? .+ (with|to) .+|"
        r"match(es|ing)? .+ (with|to) .+|"
        r"peer[- ]to[- ]peer|gig (platform|economy)|rideshare|short[- ]term rental)\b", re.I)),
    ("hardware", re.compile(
        r"\b(hardware|device|sensor|wearable|iot|robot|drone|kit|gadget|physical product|"
        r"manufactur|pcb|firmware)\b", re.I)),
    ("services", re.compile(
        r"\b(agency|consulting|managed service|staffing|outsourcing|freelance platform|"
        r"professional services|done[- ]for[- ]you|white[- ]glove)\b", re.I)),
    ("saas_subscription", re.compile(
        r"\b(saas|software as a service|b2b (tool|platform|software)|per[- ]seat|"
        r"subscription (software|platform|tool)|dashboard for (teams|businesses)|"
        r"practice management|crm)\b", re.I)),
    ("consumer_app", re.compile(
        r"\b(consumer app|mobile app|ios|android|in[- ]app purchase|freemium|"
        r"app store|for (climbers|runners|parents|students|friends|people))\b", re.I)),
)

LABELS = {
    "saas_subscription": "B2B / SaaS subscription",
    "marketplace": "Marketplace / two-sided platform",
    "consumer_app": "Consumer app (freemium / IAP)",
    "services": "Services / agency",
    "hardware": "Hardware / physical product",
    "other": "Other / unspecified",
}

# External desk-research sources Ach suggested for private-company financials (free tiers / public pages).
EXTERNAL_FINANCE_SOURCES = (
    {"name": "Crunchbase", "site": "crunchbase.com",
     "use": "funding rounds, headcount hints, categories for private startups"},
    {"name": "Glassdoor", "site": "glassdoor.com",
     "use": "role salary ranges for organizational / opex assumptions"},
    {"name": "PitchBook (limited free)", "site": "pitchbook.com",
     "use": "occasionally indexes public snippets; treat paywalled pages as unavailable"},
    {"name": "SEC EDGAR / press", "site": "sec.gov",
     "use": "only when a comparable is public; otherwise use news funding disclosures"},
)


def classify(text: str, payer: str = "", business_model: str = "") -> str:
    """Return one ARCHETYPES value from founder text + optional brief fields. Defaults carefully:

    * stated business_model / marketplace language wins;
    * business payer without marketplace/hardware/services → saas_subscription;
    * consumer payer → consumer_app;
    * otherwise other.
    """
    blob = " ".join(x for x in (text or "", business_model or "", payer or "") if x)
    for name, rx in _RULES:
        if rx.search(blob):
            return name
    if (payer or "").lower() == "business":
        return "saas_subscription"
    if (payer or "").lower() == "consumer":
        return "consumer_app"
    return "other"


def label(archetype: str) -> str:
    return LABELS.get(archetype, LABELS["other"])


def finance_queries(category: str, archetype: str) -> List[Tuple[str, str]]:
    """Extra (tool, query) seeds for financial / org-cost research by archetype."""
    cat = (category or "startup").strip() or "startup"
    common = [
        ("web_search", "site:crunchbase.com %s funding" % cat),
        ("web_search", "site:glassdoor.com %s engineer salary" % cat),
        ("web_search", "%s startup funding round crunchbase" % cat),
        ("news_search", "%s startup raises funding" % cat),
    ]
    by = {
        "saas_subscription": [
            ("web_search", "%s SaaS pricing ARPU benchmark" % cat),
            ("web_search", "%s customer acquisition cost SaaS" % cat),
            ("web_search", "site:glassdoor.com software engineer salary United States"),
        ],
        "marketplace": [
            ("web_search", "%s marketplace take rate commission" % cat),
            ("web_search", "%s two sided marketplace unit economics" % cat),
            ("web_search", "site:crunchbase.com marketplace startup funding"),
        ],
        "consumer_app": [
            ("web_search", "%s app subscription price app store" % cat),
            ("web_search", "%s freemium conversion rate" % cat),
            ("web_search", "site:glassdoor.com mobile developer salary"),
        ],
        "services": [
            ("web_search", "%s consulting hourly rate" % cat),
            ("web_search", "site:glassdoor.com %s consultant salary" % cat),
            ("web_search", "%s agency gross margin" % cat),
        ],
        "hardware": [
            ("web_search", "%s hardware bill of materials cost" % cat),
            ("web_search", "%s device manufacturing cost per unit" % cat),
            ("web_search", "site:crunchbase.com hardware startup funding"),
        ],
        "other": [
            ("web_search", "%s startup pricing model" % cat),
            ("web_search", "site:glassdoor.com startup salary"),
        ],
    }
    return common + by.get(archetype, by["other"])


def economics_notes(archetype: str) -> List[str]:
    """Plain-English caveats attached to the economics block when the default model is a stretch."""
    return {
        "marketplace": [
            "Default lean model is subscription-shaped; for a marketplace, map take-rate × GMV to an "
            "equivalent monthly contribution per active side and treat cold-start density as first-order.",
        ],
        "hardware": [
            "Default model ignores COGS inventory and tooling; treat MVP cash and variable cost as "
            "placeholders until a bill of materials is researched.",
        ],
        "services": [
            "Services businesses are capacity-constrained (hours), not seat-subscription; break-even "
            "volume should be read as billable engagements, not app installs.",
        ],
        "consumer_app": [
            "Consumer freemium usually has a low paying share; app-store fees (~15–30%) dominate contribution.",
        ],
        "saas_subscription": [
            "SaaS defaults (ARPU, churn, CAC) are heuristics until competitor and Glassdoor/Crunchbase evidence lands.",
        ],
        "other": [
            "Business archetype was unspecified; financial templates stay generic until the founder names a model.",
        ],
    }.get(archetype, [])


def summary(archetype: str) -> Dict[str, object]:
    return {
        "id": archetype if archetype in ARCHETYPES else "other",
        "label": label(archetype),
        "external_finance_sources": list(EXTERNAL_FINANCE_SOURCES),
        "economics_notes": economics_notes(archetype),
    }
