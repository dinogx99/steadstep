from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.subscription import Subscription
from app.models.user import User
from app.models.user_settings import UserSettings
from app.schemas.me import MeResponse

router = APIRouter()


@router.get("/me", response_model=MeResponse)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeResponse:
    settings = db.scalar(select(UserSettings).where(UserSettings.user_id == current_user.id))
    if settings is None:
        settings = UserSettings(
            user_id=current_user.id,
            locale="en",
            timezone="UTC",
            preferred_tone="supportive",
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)

    subscription = db.scalar(
        select(Subscription)
        .where(Subscription.user_id == current_user.id)
        .order_by(desc(Subscription.created_at))
    )
    subscription_tier = "free"
    if subscription and subscription.status in ("active", "trialing"):
        subscription_tier = subscription.tier

    return MeResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        subscription_tier=subscription_tier,
        settings=settings,
    )
