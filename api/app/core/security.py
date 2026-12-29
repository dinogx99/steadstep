from datetime import datetime, timedelta, timezone
from enum import StrEnum
import hashlib
from uuid import uuid4

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _bcrypt_input(password: str) -> bytes:
    password_bytes = password.encode("utf-8")
    if len(password_bytes) <= 72:
        return password_bytes
    # bcrypt limits input to 72 bytes; pre-hash long passwords to preserve entropy.
    return hashlib.sha256(password_bytes).digest()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_bcrypt_input(password), bcrypt.gensalt(rounds=settings.bcrypt_rounds)).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(_bcrypt_input(plain_password), password_hash.encode("utf-8"))
    except ValueError:
        return False


def create_token(
    *,
    user_id: int,
    token_type: TokenType,
    expires_delta: timedelta,
    jti: str | None = None,
) -> tuple[str, datetime, str]:
    issued_at = utc_now()
    expires_at = issued_at + expires_delta
    token_jti = jti or uuid4().hex
    payload = {
        "sub": str(user_id),
        "type": token_type.value,
        "jti": token_jti,
        "iat": int(issued_at.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, expires_at, token_jti


def create_access_token(user_id: int) -> tuple[str, datetime, str]:
    return create_token(
        user_id=user_id,
        token_type=TokenType.ACCESS,
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(user_id: int, *, jti: str | None = None) -> tuple[str, datetime, str]:
    return create_token(
        user_id=user_id,
        token_type=TokenType.REFRESH,
        expires_delta=timedelta(days=settings.refresh_token_expire_days),
        jti=jti,
    )


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise ValueError("Invalid token") from exc
