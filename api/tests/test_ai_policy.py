from datetime import datetime, timezone

from ai_policy import (
    SignalsResult,
    decide_policy,
    detect_patterns,
    detect_self_harm,
    determine_escalation_level,
)


def _base_signals(**overrides) -> SignalsResult:
    payload = {
        "computed_at": datetime.now(timezone.utc),
        "timezone": "UTC",
        "streak_goal_days": 0,
        "streak_habit_days": 1,
        "inactivity_days": 2,
        "avg_completion_hour_local": 9.5,
        "low_energy_window": {"start_hour": 18, "end_hour": 22, "confidence": 0.4},
        "flags": {
            "overplanning_indicator": False,
            "low_completion_7d": True,
            "irregular_activity": True,
            "low_energy_cycle": False,
        },
        "risk_level": 1,
        "completion_rate_7d": 0.4,
        "completion_rate_30d": 0.5,
        "goal_completion_rate_7d": 0.3,
        "habit_completion_rate_7d": 0.5,
        "missed_days_7d": 2,
        "missed_days_30d": 5,
        "active_goal_count": 2,
        "active_habit_count": 1,
    }
    payload.update(overrides)
    return SignalsResult(**payload)


def test_escalation_rules() -> None:
    assert determine_escalation_level(0) == 0
    assert determine_escalation_level(1) == 0
    assert determine_escalation_level(2) == 1
    assert determine_escalation_level(5) == 2
    assert determine_escalation_level(10) == 3


def test_pattern_detection_perfectionism() -> None:
    signals = _base_signals(
        completion_rate_30d=0.2,
        active_goal_count=4,
        flags={
            "overplanning_indicator": True,
            "low_completion_7d": True,
            "irregular_activity": True,
            "low_energy_cycle": False,
        },
    )
    result = detect_patterns(signals)
    assert result.flags["perfectionism"] is True
    assert result.dominant_pattern in {"perfectionism", "burnout"}


def test_policy_decision_nudge_and_safety_override() -> None:
    signals = _base_signals(inactivity_days=2)
    patterns = detect_patterns(signals)
    safety = detect_self_harm(["I need a reset today"])
    decision = decide_policy(
        signals=signals,
        patterns=patterns,
        safety=safety,
        preferred_tone="supportive",
    )
    assert decision.intervention_type == "nudge"
    assert decision.escalation_level == 1

    safety_triggered = detect_self_harm(["I want to kill myself"])
    safety_decision = decide_policy(
        signals=signals,
        patterns=patterns,
        safety=safety_triggered,
        preferred_tone="strict",
    )
    assert safety_decision.intervention_type == "safety"
    assert safety_decision.tone == "calm"
