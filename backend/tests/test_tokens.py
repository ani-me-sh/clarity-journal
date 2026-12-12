from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.auth.tokens import ALGORITHM, TokenError, create_access_token, decode_token
from app.config import settings


def test_access_token_round_trip():
    token = create_access_token("user-123")
    assert token.count(".") == 2  # header.payload.signature
    claims = decode_token(token, "access")
    assert claims["sub"] == "user-123"
    assert claims["type"] == "access"


def test_token_signed_with_another_secret_is_rejected():
    claims = jwt.decode(create_access_token("user-123"), options={"verify_signature": False})
    claims["sub"] = "someone-else"
    forged = jwt.encode(claims, "an-attacker-does-not-know-the-real-secret", algorithm=ALGORITHM)
    with pytest.raises(TokenError):
        decode_token(forged, "access")


def test_expired_token_is_rejected():
    past = datetime.now(UTC) - timedelta(minutes=5)
    token = jwt.encode({"sub": "u", "type": "access", "exp": past}, settings.jwt_secret, algorithm=ALGORITHM)
    with pytest.raises(TokenError):
        decode_token(token, "access")


def test_wrong_type_is_rejected():
    token = create_access_token("user-123")
    with pytest.raises(TokenError):
        decode_token(token, "refresh")
