def determine_escalation_level(inactivity_days: int) -> int:
    if inactivity_days <= 1:
        return 0
    if inactivity_days <= 4:
        return 1
    if inactivity_days <= 9:
        return 2
    return 3
