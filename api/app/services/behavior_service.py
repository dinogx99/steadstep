from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_policy import DailyLogRecord, GoalRecord, HabitRecord, compute_signals, detect_patterns
from ai_policy.models import PatternResult, SignalsResult
from app.models.behavior_profile import BehaviorProfile
from app.models.daily_log import DailyLog
from app.models.goal import Goal
from app.models.habit import Habit
from app.models.user import User
from app.models.user_settings import UserSettings


@dataclass
class BehaviorComputationResult:
    profile: BehaviorProfile
    signals: SignalsResult
    patterns: PatternResult


def compute_and_upsert_behavior_profile(db: Session, user: User) -> BehaviorComputationResult:
    settings = _get_or_create_settings(db, user.id)
    goals = list(db.scalars(select(Goal).where(Goal.user_id == user.id)).all())
    habits = list(db.scalars(select(Habit).where(Habit.user_id == user.id)).all())
    daily_logs = list(
        db.scalars(
            select(DailyLog)
            .where(DailyLog.user_id == user.id)
            .order_by(DailyLog.log_date.desc(), DailyLog.created_at.desc())
        ).all()
    )

    goal_records = [
        GoalRecord(
            id=goal.id,
            is_completed=goal.is_completed,
            created_at=_ensure_aware(goal.created_at),
        )
        for goal in goals
    ]
    habit_records = [
        HabitRecord(
            id=habit.id,
            is_active=habit.is_active,
            created_at=_ensure_aware(habit.created_at),
        )
        for habit in habits
    ]
    log_records = [
        DailyLogRecord(
            log_date=log.log_date,
            status=log.status,  # type: ignore[arg-type]
            goal_id=log.goal_id,
            habit_id=log.habit_id,
            created_at=_ensure_aware(log.created_at),
            note=log.note,
        )
        for log in daily_logs
    ]

    signals = compute_signals(
        goals=goal_records,
        habits=habit_records,
        daily_logs=log_records,
        timezone_name=settings.timezone,
        now_utc=datetime.now(timezone.utc),
    )
    patterns = detect_patterns(signals)

    profile = db.scalar(select(BehaviorProfile).where(BehaviorProfile.user_id == user.id))
    if profile is None:
        profile = BehaviorProfile(user_id=user.id, computed_at=signals.computed_at)

    flags = dict(signals.flags)
    flags["patterns"] = patterns.flags
    flags["dominant_pattern"] = patterns.dominant_pattern

    profile.computed_at = signals.computed_at
    profile.streak_goal_days = signals.streak_goal_days
    profile.streak_habit_days = signals.streak_habit_days
    profile.inactivity_days = signals.inactivity_days
    profile.avg_completion_hour_local = signals.avg_completion_hour_local
    profile.low_energy_window = signals.low_energy_window
    profile.flags = flags
    profile.risk_level = max(signals.risk_level, patterns.risk_level)

    db.add(profile)
    db.flush()
    return BehaviorComputationResult(profile=profile, signals=signals, patterns=patterns)


def get_behavior_profile(db: Session, user_id: int) -> BehaviorProfile | None:
    return db.scalar(select(BehaviorProfile).where(BehaviorProfile.user_id == user_id))


def _get_or_create_settings(db: Session, user_id: int) -> UserSettings:
    settings = db.scalar(select(UserSettings).where(UserSettings.user_id == user_id))
    if settings:
        return settings

    settings = UserSettings(
        user_id=user_id,
        locale="en",
        timezone="UTC",
        preferred_tone="supportive",
    )
    db.add(settings)
    db.flush()
    return settings


def _ensure_aware(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
