from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.subscription import Subscription

PLAN_LIMITS: dict[str, int | None] = {
    "free": 1,
    "plus": 5,
    "pro": None,
}


def get_active_subscription_tier(db: Session, user_id: int) -> str:
    subscription = db.scalar(
        select(Subscription)
        .where(Subscription.user_id == user_id, Subscription.status.in_(("active", "trialing")))
        .order_by(desc(Subscription.created_at))
    )
    if not subscription:
        return "free"
    return subscription.tier


def get_goal_limit_for_user(db: Session, user_id: int) -> int | None:
    tier = get_active_subscription_tier(db, user_id)
    return PLAN_LIMITS.get(tier, PLAN_LIMITS["free"])
