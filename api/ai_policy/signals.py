from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from statistics import mean, pstdev
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from ai_policy.models import DailyLogRecord, GoalRecord, HabitRecord, SignalsResult


def compute_signals(
    *,
    goals: list[GoalRecord],
    habits: list[HabitRecord],
    daily_logs: list[DailyLogRecord],
    timezone_name: str,
    now_utc: datetime | None = None,
) -> SignalsResult:
    now = now_utc or datetime.now(timezone.utc)
    timezone_value = _safe_timezone(timezone_name)
    now_local = now.astimezone(timezone_value)
    today_local = now_local.date()

    active_goal_count = sum(1 for goal in goals if not goal.is_completed)
    active_habit_count = sum(1 for habit in habits if habit.is_active)

    goal_done_dates = _done_dates(daily_logs, target="goal")
    habit_done_dates = _done_dates(daily_logs, target="habit")

    streak_goal_days = _streak_length(today_local, goal_done_dates)
    streak_habit_days = _streak_length(today_local, habit_done_dates)

    completion_rate_7d = _completion_rate(daily_logs, today_local, days=7)
    completion_rate_30d = _completion_rate(daily_logs, today_local, days=30)
    goal_completion_rate_7d = _completion_rate(daily_logs, today_local, days=7, target="goal")
    habit_completion_rate_7d = _completion_rate(daily_logs, today_local, days=7, target="habit")
    missed_days_7d = _missed_days(daily_logs, today_local, days=7)
    missed_days_30d = _missed_days(daily_logs, today_local, days=30)

    last_log_date = max((log.log_date for log in daily_logs), default=None)
    inactivity_days = 0 if last_log_date is None else max((today_local - last_log_date).days, 0)

    completion_hours = _completion_hours_local(daily_logs, timezone_value)
    avg_completion_hour_local = round(mean(completion_hours), 2) if completion_hours else None
    low_energy_window = _low_energy_window(completion_hours)

    activity_dates = sorted({log.log_date for log in daily_logs})
    regularity_score = _regularity_score(activity_dates)
    overplanning_indicator = active_goal_count >= 3 and completion_rate_30d < 0.45
    low_energy_cycle = bool(low_energy_window.get("confidence", 0.0) >= 0.4 and low_energy_window["start_hour"] >= 18)

    risk_level = 0
    if inactivity_days >= 10 or completion_rate_30d <= 0.15:
        risk_level = 3
    elif inactivity_days >= 5 or completion_rate_7d <= 0.25:
        risk_level = 2
    elif inactivity_days >= 2 or completion_rate_7d <= 0.5:
        risk_level = 1

    flags = {
        "overplanning_indicator": overplanning_indicator,
        "low_completion_7d": completion_rate_7d < 0.5,
        "irregular_activity": regularity_score < 0.45,
        "low_energy_cycle": low_energy_cycle,
        "regularity_score": regularity_score,
    }

    return SignalsResult(
        computed_at=now,
        timezone=timezone_value.key,
        streak_goal_days=streak_goal_days,
        streak_habit_days=streak_habit_days,
        inactivity_days=inactivity_days,
        avg_completion_hour_local=avg_completion_hour_local,
        low_energy_window=low_energy_window,
        flags=flags,
        risk_level=risk_level,
        completion_rate_7d=completion_rate_7d,
        completion_rate_30d=completion_rate_30d,
        goal_completion_rate_7d=goal_completion_rate_7d,
        habit_completion_rate_7d=habit_completion_rate_7d,
        missed_days_7d=missed_days_7d,
        missed_days_30d=missed_days_30d,
        active_goal_count=active_goal_count,
        active_habit_count=active_habit_count,
    )


def _safe_timezone(timezone_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError:
        return ZoneInfo("UTC")


def _done_dates(logs: list[DailyLogRecord], *, target: str) -> set[date]:
    dates: set[date] = set()
    for log in logs:
        if target == "goal" and log.goal_id is None:
            continue
        if target == "habit" and log.habit_id is None:
            continue
        if log.status in {"done", "partial"}:
            dates.add(log.log_date)
    return dates


def _streak_length(today_local: date, done_dates: set[date]) -> int:
    streak = 0
    cursor = today_local
    while cursor in done_dates:
        streak += 1
        cursor = cursor - timedelta(days=1)
    return streak


def _completion_rate(logs: list[DailyLogRecord], today_local: date, *, days: int, target: str | None = None) -> float:
    start = today_local - timedelta(days=days - 1)
    filtered: list[DailyLogRecord] = []
    for log in logs:
        if not (start <= log.log_date <= today_local):
            continue
        if target == "goal" and log.goal_id is None:
            continue
        if target == "habit" and log.habit_id is None:
            continue
        filtered.append(log)

    if not filtered:
        return 0.0

    score = 0.0
    for log in filtered:
        if log.status == "done":
            score += 1.0
        elif log.status == "partial":
            score += 0.5
    return round(score / len(filtered), 4)


def _missed_days(logs: list[DailyLogRecord], today_local: date, *, days: int) -> int:
    start = today_local - timedelta(days=days - 1)
    dates = {
        log.log_date
        for log in logs
        if start <= log.log_date <= today_local and log.status == "missed"
    }
    return len(dates)


def _completion_hours_local(logs: list[DailyLogRecord], timezone_value: ZoneInfo) -> list[float]:
    hours: list[float] = []
    for log in logs:
        if log.status not in {"done", "partial"} or log.created_at is None:
            continue
        local_dt = log.created_at.astimezone(timezone_value)
        hours.append(local_dt.hour + (local_dt.minute / 60.0))
    return hours


def _low_energy_window(hours: list[float]) -> dict[str, float | int]:
    if not hours:
        return {"start_hour": 18, "end_hour": 22, "confidence": 0.0}

    buckets: dict[int, int] = defaultdict(int)
    for hour in hours:
        bucket_start = int(hour // 4) * 4
        buckets[bucket_start] += 1

    weakest_start, weakest_count = min(buckets.items(), key=lambda item: item[1])
    strongest_count = max(buckets.values())
    confidence = 0.0
    if strongest_count > 0:
        confidence = round(1.0 - (weakest_count / strongest_count), 2)

    return {
        "start_hour": int(weakest_start),
        "end_hour": int((weakest_start + 4) % 24),
        "confidence": confidence,
    }


def _regularity_score(activity_dates: list[date]) -> float:
    if len(activity_dates) <= 2:
        return 1.0 if activity_dates else 0.0

    gaps = []
    for index in range(1, len(activity_dates)):
        gaps.append((activity_dates[index] - activity_dates[index - 1]).days)

    gap_std = pstdev(gaps) if len(gaps) > 1 else 0.0
    normalized = max(0.0, 1.0 - (gap_std / 3.0))
    return round(normalized, 3)
