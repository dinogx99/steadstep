from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import AiInterventionResponse, BehaviorProfileResponse
from app.services.intervention_service import (
    create_intervention_for_user,
    get_or_compute_behavior_profile,
    list_recent_interventions,
)

router = APIRouter()


@router.post("/check-in/run", response_model=AiInterventionResponse)
def run_check_in(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AiInterventionResponse:
    intervention = create_intervention_for_user(db, user_id=current_user.id, channel="inapp", trigger="manual")
    return intervention


@router.get("/interventions", response_model=list[AiInterventionResponse])
def get_interventions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AiInterventionResponse]:
    return list_recent_interventions(db, user_id=current_user.id, limit=30)


@router.get("/behavior-profile", response_model=BehaviorProfileResponse)
def get_behavior_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BehaviorProfileResponse:
    profile = get_or_compute_behavior_profile(db, user_id=current_user.id)
    return profile
