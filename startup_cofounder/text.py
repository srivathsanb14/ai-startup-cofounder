"""Small text and number formatting helpers shared by the report and validators."""
from __future__ import annotations

import re
from urllib.parse import urlparse


def money(x) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    for unit, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if x >= div:
            return "%s$%.1f%s" % (sign, x / div, unit)
    return "%s$%.0f" % (sign, x)


def domain(url: str) -> str:
    try:
        host = (urlparse(url or "").hostname or "").lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def short(text, limit: int = 140) -> str:
    """Shorten at a sentence or word boundary; never mid-word."""
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    end = max(cut.rfind(". "), cut.rfind("; "))
    if end > limit // 2:
        return cut[:end + 1]
    return cut[: cut.rfind(" ")].rstrip(",;:") + "…"
