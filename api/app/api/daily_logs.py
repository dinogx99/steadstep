from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.daily_log import DailyLog
from app.models.goal import Goal
from app.models.habit import Habit
from app.models.user import User
from app.schemas.daily_log import DailyLogCreate, DailyLogResponse, DailyLogUpdate

router = APIRouter()


@router.post("", response_model=DailyLogResponse, status_code=status.HTTP_201_CREATED)
def create_daily_log(
    payload: DailyLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyLogResponse:
    _validate_target_ownership(db, current_user.id, payload.goal_id, payload.habit_id)
    daily_log = DailyLog(
        user_id=current_user.id,
        goal_id=payload.goal_id,
        habit_id=payload.habit_id,
        log_date=payload.log_date,
        status=payload.status,
        note=payload.note,
        value_int=payload.value_int,
    )
    db.add(daily_log)
    db.commit()
    db.refresh(daily_log)
    return daily_log


@router.put("/{daily_log_id}", response_model=DailyLogResponse)
def update_daily_log(
    daily_log_id: int,
    payload: DailyLogUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyLogResponse:
    daily_log = _get_user_daily_log(db, current_user.id, daily_log_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(daily_log, field, value)
    db.add(daily_log)
    db.commit()
    db.refresh(daily_log)
    return daily_log


@router.patch("/{daily_log_id}", response_model=DailyLogResponse)
def patch_daily_log(
    daily_log_id: int,
    payload: DailyLogUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyLogResponse:
    return update_daily_log(daily_log_id=daily_log_id, payload=payload, current_user=current_user, db=db)


@router.get("", response_model=list[DailyLogResponse])
def list_daily_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    goal_id: int | None = Query(default=None),
    habit_id: int | None = Query(default=None),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
) -> list[DailyLogResponse]:
    filters = [DailyLog.user_id == current_user.id]
    if goal_id is not None:
        filters.append(DailyLog.goal_id == goal_id)
    if habit_id is not None:
        filters.append(DailyLog.habit_id == habit_id)
    if date_from is not None:
        filters.append(DailyLog.log_date >= date_from)
    if date_to is not None:
        filters.append(DailyLog.log_date <= date_to)

    query = select(DailyLog).where(and_(*filters)).order_by(DailyLog.log_date.desc(), DailyLog.created_at.desc())
    return list(db.scalars(query).all())


def _get_user_daily_log(db: Session, user_id: int, daily_log_id: int) -> DailyLog:
    daily_log = db.scalar(select(DailyLog).where(DailyLog.id == daily_log_id, DailyLog.user_id == user_id))
    if not daily_log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Daily log not found")
    return daily_log


def _validate_target_ownership(db: Session, user_id: int, goal_id: int | None, habit_id: int | None) -> None:
    if goal_id is not None:
        goal = db.scalar(select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id))
        if not goal:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Goal target not found")
    if habit_id is not None:
        habit = db.scalar(select(Habit).where(Habit.id == habit_id, Habit.user_id == user_id))
        if not habit:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit target not found")
