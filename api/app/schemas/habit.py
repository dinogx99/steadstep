from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    frequency: str = Field(default="daily", min_length=1, max_length=32)
    target_per_week: int | None = Field(default=None, ge=1, le=7)


class HabitUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    frequency: str | None = Field(default=None, min_length=1, max_length=32)
    target_per_week: int | None = Field(default=None, ge=1, le=7)
    is_active: bool | None = None


class HabitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    name: str
    description: str | None = None
    frequency: str
    target_per_week: int | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
