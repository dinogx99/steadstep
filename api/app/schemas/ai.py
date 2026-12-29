from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Tone = Literal["supportive", "strict", "calm", "humorous"]
InterventionType = Literal["checkin", "nudge", "escalation", "safety"]
PatternType = Literal["perfectionism", "burnout", "distraction", "fear_of_failure", "low_energy"]
ChannelType = Literal["push", "email", "inapp"]


class BehaviorProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    computed_at: datetime
    streak_goal_days: int
    streak_habit_days: int
    inactivity_days: int
    avg_completion_hour_local: float | None = None
    low_energy_window: dict[str, Any]
    flags: dict[str, Any]
    risk_level: int


class AiInterventionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    user_id: int
    type: InterventionType
    pattern: PatternType | None = None
    tone: Tone
    priority: int
    title: str
    message: str
    channel: ChannelType
    decided_at: datetime
    scheduled_for: datetime
    metadata: dict[str, Any] = Field(alias="metadata_json")
