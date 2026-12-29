from ai_policy.models import PatternResult, SignalsResult

_PATTERN_ORDER = [
    "burnout",
    "fear_of_failure",
    "perfectionism",
    "distraction",
    "low_energy",
]


def detect_patterns(signals: SignalsResult) -> PatternResult:
    flags: dict[str, bool] = {
        "perfectionism": bool(signals.flags.get("overplanning_indicator", False) and signals.completion_rate_30d < 0.5),
        "burnout": bool(signals.inactivity_days >= 5 or (signals.completion_rate_7d <= 0.25 and signals.completion_rate_30d <= 0.45)),
        "distraction": bool(2 <= signals.missed_days_7d <= 5 and signals.inactivity_days < 5),
        "fear_of_failure": bool(
            signals.active_goal_count > 0
            and signals.goal_completion_rate_7d + 0.2 < signals.habit_completion_rate_7d
            and signals.missed_days_7d >= 2
        ),
        "low_energy": bool(signals.flags.get("low_energy_cycle", False) or signals.avg_completion_hour_local is None),
    }

    detected_patterns = [pattern for pattern, is_detected in flags.items() if is_detected]
    dominant_pattern = next((pattern for pattern in _PATTERN_ORDER if flags.get(pattern)), None)

    risk_level = signals.risk_level
    if flags["burnout"] and signals.inactivity_days >= 10:
        risk_level = max(risk_level, 3)
    elif flags["burnout"] or flags["fear_of_failure"]:
        risk_level = max(risk_level, 2)
    elif detected_patterns:
        risk_level = max(risk_level, 1)

    return PatternResult(
        flags=flags,  # type: ignore[arg-type]
        detected_patterns=detected_patterns,  # type: ignore[arg-type]
        dominant_pattern=dominant_pattern,  # type: ignore[arg-type]
        risk_level=min(risk_level, 3),
    )
