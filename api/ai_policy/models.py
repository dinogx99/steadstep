from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

Locale = Literal["en", "ar"]
Tone = Literal["supportive", "strict", "calm", "humorous"]
InterventionType = Literal["checkin", "nudge", "escalation", "safety"]
PatternName = Literal["perfectionism", "burnout", "distraction", "fear_of_failure", "low_energy"]


class GoalRecord(BaseModel):
    id: int
    is_completed: bool = False
    created_at: datetime | None = None


class HabitRecord(BaseModel):
    id: int
    is_active: bool = True
    created_at: datetime | None = None


class DailyLogRecord(BaseModel):
    log_date: date
    status: Literal["done", "missed", "partial"]
    goal_id: int | None = None
    habit_id: int | None = None
    created_at: datetime | None = None
    note: str | None = None


class SignalsResult(BaseModel):
    computed_at: datetime
    timezone: str
    streak_goal_days: int = Field(ge=0)
    streak_habit_days: int = Field(ge=0)
    inactivity_days: int = Field(ge=0)
    avg_completion_hour_local: float | None = Field(default=None, ge=0.0, le=23.99)
    low_energy_window: dict[str, Any] = Field(default_factory=dict)
    flags: dict[str, Any] = Field(default_factory=dict)
    risk_level: int = Field(ge=0, le=3)
    completion_rate_7d: float = Field(ge=0.0, le=1.0)
    completion_rate_30d: float = Field(ge=0.0, le=1.0)
    goal_completion_rate_7d: float = Field(ge=0.0, le=1.0)
    habit_completion_rate_7d: float = Field(ge=0.0, le=1.0)
    missed_days_7d: int = Field(ge=0)
    missed_days_30d: int = Field(ge=0)
    active_goal_count: int = Field(ge=0)
    active_habit_count: int = Field(ge=0)


class PatternResult(BaseModel):
    flags: dict[PatternName, bool]
    detected_patterns: list[PatternName] = Field(default_factory=list)
    dominant_pattern: PatternName | None = None
    risk_level: int = Field(ge=0, le=3, default=0)

    @field_validator("detected_patterns")
    @classmethod
    def _dedupe_patterns(cls, value: list[PatternName]) -> list[PatternName]:
        return list(dict.fromkeys(value))


class SafetyAssessment(BaseModel):
    is_triggered: bool = False
    matched_terms: list[str] = Field(default_factory=list)
    disable_strict_tone_until: datetime | None = None
    neutral_only_until: datetime | None = None

    @model_validator(mode="after")
    def _validate_trigger(self) -> "SafetyAssessment":
        if self.is_triggered and not self.disable_strict_tone_until:
            raise ValueError("disable_strict_tone_until is required when safety is triggered")
        return self


class PolicyDecision(BaseModel):
    intervention_type: InterventionType
    tone: Tone
    priority: int = Field(ge=1, le=100)
    escalation_level: int = Field(ge=0, le=3)
    pattern: PatternName | None = None
    rationale: str
    next_checkin_at: datetime
    decided_at: datetime


class LocalizedMessage(BaseModel):
    locale: Locale
    title: str = Field(min_length=1, max_length=180)
    message: str = Field(min_length=1, max_length=2000)


class BilingualMessageBundle(BaseModel):
    messages: list[LocalizedMessage]

    @field_validator("messages")
    @classmethod
    def _must_have_en_and_ar(cls, value: list[LocalizedMessage]) -> list[LocalizedMessage]:
        locales = sorted({item.locale for item in value})
        if locales != ["ar", "en"]:
            raise ValueError("messages must include exactly two locales: en and ar")
        if len(value) != 2:
            raise ValueError("messages must contain exactly two objects")
        return value

    def for_locale(self, locale: Locale) -> LocalizedMessage:
        for item in self.messages:
            if item.locale == locale:
                return item
        for item in self.messages:
            if item.locale == "en":
                return item
        return self.messages[0]
