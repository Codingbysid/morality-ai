"""Anonymity checks for the blind competition PDF source."""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Sequence

# Identifiers that must not appear in the blind manuscript text.
LEAK_PATTERNS = (
    re.compile(r"siddharth", re.I),
    re.compile(r"codingbysid", re.I),
    re.compile(r"github\.com/", re.I),
    re.compile(r"@[a-z0-9.-]+\.[a-z]{2,}", re.I),
)


def find_leaks(text: str, extra_needles: Sequence[str] = ()) -> List[str]:
    hits = []
    for pattern in LEAK_PATTERNS:
        if pattern.search(text):
            hits.append(pattern.pattern)
    for needle in extra_needles:
        if needle and needle.lower() in text.lower():
            hits.append(needle)
    return hits


def strip_identifiers(text: str) -> str:
    cleaned = text
    cleaned = re.sub(r"github\.com/\S+", "[repository omitted for blind review]", cleaned, flags=re.I)
    cleaned = re.sub(r"codingbysid", "[omitted]", cleaned, flags=re.I)
    cleaned = re.sub(r"siddharth(?:\s+gupta)?", "[omitted]", cleaned, flags=re.I)
    return cleaned


def assert_blind(path: Path) -> None:
    leaks = find_leaks(path.read_text(encoding="utf-8"))
    if leaks:
        raise SystemExit("Author identifier leak in blind text: " + ", ".join(leaks))
