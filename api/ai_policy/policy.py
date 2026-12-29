from __future__ import annotations

from datetime import datetime, timedelta, timezone

from ai_policy.escalation import determine_escalation_level
from ai_policy.models import PatternResult, PolicyDecision, SafetyAssessment, SignalsResult, Tone


def decide_policy(
    *,
    signals: SignalsResult,
    patterns: PatternResult,
    safety: SafetyAssessment,
    preferred_tone: Tone,
    now_utc: datetime | None = None,
) -> PolicyDecision:
    now = now_utc or datetime.now(timezone.utc)

    if safety.is_triggered:
        return PolicyDecision(
            intervention_type="safety",
            tone="calm",
            priority=100,
            escalation_level=3,
            pattern=patterns.dominant_pattern,
            rationale="Safety trigger detected; switch to neutral supportive check-ins for 72 hours.",
            next_checkin_at=now + timedelta(hours=24),
            decided_at=now,
        )

    escalation_level = determine_escalation_level(signals.inactivity_days)
    if escalation_level == 0:
        intervention_type = "checkin"
    elif escalation_level == 1:
        intervention_type = "nudge"
    else:
        intervention_type = "escalation"

    tone = _decide_tone(
        preferred_tone=preferred_tone,
        dominant_pattern=patterns.dominant_pattern,
        escalation_level=escalation_level,
        strict_blocked_until=safety.disable_strict_tone_until,
        now_utc=now,
    )
    priority = _priority_for(escalation_level=escalation_level, has_pattern=patterns.dominant_pattern is not None)
    next_checkin_at = _next_checkin_time(now=now, escalation_level=escalation_level)
    rationale = _build_rationale(
        escalation_level=escalation_level,
        dominant_pattern=patterns.dominant_pattern,
        inactivity_days=signals.inactivity_days,
    )

    return PolicyDecision(
        intervention_type=intervention_type,
        tone=tone,
        priority=priority,
        escalation_level=escalation_level,
        pattern=patterns.dominant_pattern,
        rationale=rationale,
        next_checkin_at=next_checkin_at,
        decided_at=now,
    )


def _decide_tone(
    *,
    preferred_tone: Tone,
    dominant_pattern: str | None,
    escalation_level: int,
    strict_blocked_until: datetime | None,
    now_utc: datetime,
) -> Tone:
    if strict_blocked_until and strict_blocked_until > now_utc and preferred_tone == "strict":
        return "supportive"
    if dominant_pattern in {"burnout", "low_energy"}:
        return "calm"
    if escalation_level >= 2 and preferred_tone == "strict":
        return "strict"
    return preferred_tone


def _priority_for(*, escalation_level: int, has_pattern: bool) -> int:
    priority = 20 + escalation_level * 20
    if has_pattern:
        priority += 5
    return min(priority, 100)


def _next_checkin_time(*, now: datetime, escalation_level: int) -> datetime:
    if escalation_level <= 1:
        return now + timedelta(hours=24)
    if escalation_level == 2:
        return now + timedelta(hours=12)
    return now + timedelta(hours=6)


def _build_rationale(*, escalation_level: int, dominant_pattern: str | None, inactivity_days: int) -> str:
    pattern_part = f" Pattern detected: {dominant_pattern}." if dominant_pattern else ""
    return (
        f"Inactivity for {inactivity_days} day(s) mapped to escalation level {escalation_level}."
        f"{pattern_part} Deterministic accountability rule applied."
    )
