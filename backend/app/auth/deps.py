from typing import Annotated

from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth.tokens import TokenError, decode_token
from app.db import get_db

# Reads "Authorization: Bearer <token>". auto_error=False so we return our own 401 message.
_bearer = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail, headers={"WWW-Authenticate": "Bearer"})


async def get_current_user(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> dict:
    if creds is None:
        raise _unauthorized("Not logged in")
    try:
        claims = decode_token(creds.credentials, "access")
    except TokenError:
        raise _unauthorized("Invalid or expired token") from None
    user = await get_db().users.find_one({"_id": ObjectId(claims["sub"])})
    if user is None:
        raise _unauthorized("User no longer exists")
    return user


# Use as a route parameter type: `user: CurrentUser`
CurrentUser = Annotated[dict, Depends(get_current_user)]
