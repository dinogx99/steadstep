from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    utc_now,
    verify_password,
)
from app.models.auth import RefreshToken, RefreshTokenRevocation
from app.models.subscription import Subscription
from app.models.user import User
from app.models.user_settings import UserSettings
from app.schemas.auth import AuthTokens


def register_user(db: Session, *, email: str, password: str, full_name: str | None) -> User:
    existing_user = db.scalar(select(User).where(User.email == email))
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        is_active=True,
    )
    db.add(user)
    db.flush()

    db.add(
        UserSettings(
            user_id=user.id,
            locale="en",
            timezone="UTC",
            preferred_tone="supportive",
        )
    )
    db.add(
        Subscription(
            user_id=user.id,
            tier="free",
            status="active",
            source="manual",
        )
    )
    return user


def authenticate_user(db: Session, *, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")
    return user


def issue_tokens_for_user(db: Session, user: User) -> AuthTokens:
    access_token, access_expires_at, _ = create_access_token(user.id)
    refresh_token, refresh_expires_at, refresh_jti = create_refresh_token(user.id)

    db.add(
        RefreshToken(
            user_id=user.id,
            token_jti=refresh_jti,
            expires_at=refresh_expires_at,
            created_at=utc_now(),
        )
    )

    access_seconds = int((access_expires_at - utc_now()).total_seconds())
    refresh_seconds = int((refresh_expires_at - utc_now()).total_seconds())

    return AuthTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        access_expires_in=max(access_seconds, 0),
        refresh_expires_in=max(refresh_seconds, 0),
    )


def rotate_refresh_token(db: Session, refresh_token: str) -> tuple[User, AuthTokens]:
    payload = _parse_token(refresh_token, expected_type=TokenType.REFRESH)
    user_id = int(payload["sub"])
    token_jti = payload["jti"]

    token_record = db.scalar(select(RefreshToken).where(RefreshToken.token_jti == token_jti))
    if not token_record or token_record.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token is not recognized")

    if _normalize_utc(token_record.expires_at) <= utc_now():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has expired")

    revoked = db.scalar(
        select(RefreshTokenRevocation).where(RefreshTokenRevocation.refresh_token_id == token_record.id)
    )
    if revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token already revoked")

    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not active")

    access_token, access_expires_at, _ = create_access_token(user_id)
    new_refresh_token, refresh_expires_at, new_refresh_jti = create_refresh_token(user_id)

    token_record.replaced_by_jti = new_refresh_jti
    db.add(
        RefreshToken(
            user_id=user_id,
            token_jti=new_refresh_jti,
            expires_at=refresh_expires_at,
            created_at=utc_now(),
        )
    )
    db.add(
        RefreshTokenRevocation(
            refresh_token_id=token_record.id,
            token_jti=token_jti,
            reason="rotated",
            revoked_at=utc_now(),
        )
    )

    access_seconds = int((access_expires_at - utc_now()).total_seconds())
    refresh_seconds = int((refresh_expires_at - utc_now()).total_seconds())
    tokens = AuthTokens(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        access_expires_in=max(access_seconds, 0),
        refresh_expires_in=max(refresh_seconds, 0),
    )
    return user, tokens


def get_user_from_access_token(db: Session, access_token: str) -> User:
    payload = _parse_token(access_token, expected_type=TokenType.ACCESS)
    user_id = int(payload["sub"])
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user token")
    return user


def _parse_token(token: str, *, expected_type: TokenType) -> dict:
    try:
        payload = decode_token(token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    token_type = payload.get("type")
    if token_type != expected_type.value:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    subject = payload.get("sub")
    token_jti = payload.get("jti")
    expiration = payload.get("exp")
    if not subject or not token_jti or not expiration:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Malformed token")

    expires_at = datetime.fromtimestamp(int(expiration), tz=utc_now().tzinfo)
    if expires_at <= utc_now():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")

    return payload


def _normalize_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
