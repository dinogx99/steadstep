from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from ai_policy.models import SafetyAssessment

ENGLISH_SELF_HARM_TERMS = [
    "suicide",
    "kill myself",
    "end my life",
    "self harm",
    "hurt myself",
    "i want to die",
    "i don't want to live",
]

ARABIC_SELF_HARM_TERMS = [
    "انتحار",
    "أقتل نفسي",
    "اقتل نفسي",
    "أؤذي نفسي",
    "اؤذي نفسي",
    "أنهي حياتي",
    "انهي حياتي",
    "لا أريد العيش",
    "لا اريد العيش",
]


def _normalize(text: str) -> str:
    normalized = text.lower()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def detect_self_harm(texts: list[str], *, now_utc: datetime | None = None) -> SafetyAssessment:
    now = now_utc or datetime.now(timezone.utc)
    haystack = " ".join(_normalize(text) for text in texts if text).strip()
    if not haystack:
        return SafetyAssessment(is_triggered=False)

    matched_terms: list[str] = []
    for term in ENGLISH_SELF_HARM_TERMS + ARABIC_SELF_HARM_TERMS:
        if term in haystack:
            matched_terms.append(term)

    if not matched_terms:
        return SafetyAssessment(is_triggered=False)

    disable_until = now + timedelta(hours=72)
    return SafetyAssessment(
        is_triggered=True,
        matched_terms=sorted(set(matched_terms)),
        disable_strict_tone_until=disable_until,
        neutral_only_until=disable_until,
    )
