from datetime import time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


LocaleType = Literal["en", "ar"]
ToneType = Literal["supportive", "strict", "calm", "humorous"]


class UserSettingsUpdate(BaseModel):
    locale: LocaleType | None = None
    timezone: str | None = Field(default=None, min_length=1, max_length=64)
    preferred_tone: ToneType | None = None
    quiet_hours_start: time | None = None
    quiet_hours_end: time | None = None


class UserSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    locale: LocaleType
    timezone: str
    preferred_tone: ToneType
    quiet_hours_start: time | None = None
    quiet_hours_end: time | None = None
