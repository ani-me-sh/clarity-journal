import secrets
from datetime import UTC, datetime, timedelta

import jwt

from app.config import settings

ALGORITHM = "HS256"


class TokenError(Exception):
    pass


def create_access_token(user_id: str) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def new_jti() -> str:
    """A random id for one refresh token. Each refresh gets a new one (rotation)."""
    return secrets.token_urlsafe(24)


def create_refresh_token(user_id: str, session_id: str, jti: str) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "sid": session_id,  # which login (sessions document) this belongs to
        "jti": jti,  # which generation of the token this is
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=settings.refresh_token_days),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def decode_token(token: str, expected_type: str) -> dict:
    """Verify signature and expiry; return the claims. Raises TokenError on anything wrong."""
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "type", "exp"]},
        )
    except jwt.PyJWTError as exc:
        raise TokenError(str(exc)) from None
    if claims["type"] != expected_type:
        raise TokenError(f"expected a {expected_type} token")
    return claims
