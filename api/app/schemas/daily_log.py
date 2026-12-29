from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DailyLogCreate(BaseModel):
    goal_id: int | None = None
    habit_id: int | None = None
    log_date: date
    status: str = Field(default="done", pattern="^(done|missed|partial)$")
    note: str | None = None
    value_int: int | None = None

    @model_validator(mode="after")
    def validate_target(self) -> "DailyLogCreate":
        if (self.goal_id is None and self.habit_id is None) or (self.goal_id is not None and self.habit_id is not None):
            raise ValueError("Exactly one of goal_id or habit_id must be provided")
        return self


class DailyLogUpdate(BaseModel):
    status: str | None = Field(default=None, pattern="^(done|missed|partial)$")
    note: str | None = None
    value_int: int | None = None


class DailyLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    goal_id: int | None = None
    habit_id: int | None = None
    log_date: date
    status: str
    note: str | None = None
    value_int: int | None = None
    created_at: datetime
    updated_at: datetime
