from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import AuthResponse, LoginRequest, RefreshRequest, RegisterRequest
from app.services.auth_service import authenticate_user, issue_tokens_for_user, register_user, rotate_refresh_token

router = APIRouter()


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user = register_user(db, email=payload.email.lower(), password=payload.password, full_name=payload.full_name)
    tokens = issue_tokens_for_user(db, user)
    db.commit()
    db.refresh(user)
    return AuthResponse(user=user, tokens=tokens)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user = authenticate_user(db, email=payload.email.lower(), password=payload.password)
    tokens = issue_tokens_for_user(db, user)
    db.commit()
    db.refresh(user)
    return AuthResponse(user=user, tokens=tokens)


@router.post("/refresh", response_model=AuthResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user, tokens = rotate_refresh_token(db, payload.refresh_token)
    db.commit()
    return AuthResponse(user=user, tokens=tokens)
