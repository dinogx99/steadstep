from typing import Literal

from pydantic import BaseModel

from app.schemas.user_settings import UserSettingsResponse

SubscriptionTier = Literal["free", "plus", "pro"]


class MeResponse(BaseModel):
    id: int
    email: str
    full_name: str | None = None
    subscription_tier: SubscriptionTier
    settings: UserSettingsResponse
