from datetime import UTC, datetime
from typing import Annotated

from bson import ObjectId
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from pymongo.errors import DuplicateKeyError

from app.auth import rate_limit, sessions
from app.auth.deps import CurrentUser
from app.auth.hashing import hash_password, verify_password
from app.auth.models import LoginIn, LoginOut, RegisterIn, UserOut, user_out
from app.auth.tokens import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.config import settings
from app.db import get_db

router = APIRouter(prefix="/api", tags=["auth"])

REFRESH_COOKIE = "refresh_token"
COOKIE_PATH = "/api/auth"  # the browser sends the cookie to /api/auth/* only, never to data routes


def check_origin(request: Request) -> None:
    """CSRF defence in depth: browsers always send Origin on POST. No Origin = not a browser (e.g. curl)."""
    origin = request.headers.get("origin")
    if origin is not None and origin != settings.app_origin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Origin not allowed")


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        REFRESH_COOKIE,
        token,
        max_age=settings.refresh_token_days * 24 * 3600,
        path=COOKIE_PATH,
        httponly=True,  # JavaScript can't read it
        samesite="strict",  # not sent on requests started by other sites
        secure=settings.cookie_secure,  # HTTPS only in production
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE, path=COOKIE_PATH, httponly=True, samesite="strict", secure=settings.cookie_secure)


def _unauthorized(response: Response, detail: str) -> HTTPException:
    # Raising discards `response`, so the clearing cookie goes on the exception's headers instead.
    _clear_refresh_cookie(response)
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail, headers={"set-cookie": response.headers["set-cookie"]})


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
async def register(body: RegisterIn) -> UserOut:
    doc = {
        "email": body.email.lower(),
        "password_hash": hash_password(body.password),
        "display_name": body.display_name.strip(),
        "timezone": body.timezone,
        "created_at": datetime.now(UTC),
    }
    try:
        result = await get_db().users.insert_one(doc)
    except DuplicateKeyError:
        # The unique index on email does the duplicate check for us, even under races.
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None
    doc["_id"] = result.inserted_id
    return user_out(doc)


@router.post("/auth/login")
async def login(body: LoginIn, request: Request, response: Response) -> LoginOut:
    email, ip = body.email.lower(), _client_ip(request)
    if await rate_limit.is_blocked(email, ip):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many failed logins. Try again in 15 minutes.")
    user = await get_db().users.find_one({"email": email})
    if not verify_password(body.password, user["password_hash"] if user else None):
        await rate_limit.record_failure(email, ip)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    await rate_limit.clear_failures(email, ip)

    user_id = str(user["_id"])
    session_id, jti = await sessions.create_session(user["_id"], request.headers.get("user-agent", ""))
    _set_refresh_cookie(response, create_refresh_token(user_id, session_id, jti))
    return LoginOut(access_token=create_access_token(user_id), user=user_out(user))


@router.post("/auth/refresh", dependencies=[Depends(check_origin)])
async def refresh(response: Response, refresh_token: Annotated[str | None, Cookie()] = None) -> LoginOut:
    if refresh_token is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No session")
    try:
        claims = decode_token(refresh_token, "refresh")
    except TokenError:
        raise _unauthorized(response, "Session expired") from None

    user_id = ObjectId(claims["sub"])
    result, jti = await sessions.rotate_session(claims["sid"], user_id, claims["jti"])
    if result == "reuse":
        raise _unauthorized(response, "Refresh token was already used; session revoked")
    if result == "missing":
        raise _unauthorized(response, "Session ended")
    user = await get_db().users.find_one({"_id": user_id})
    if user is None:
        raise _unauthorized(response, "User no longer exists")

    _set_refresh_cookie(response, create_refresh_token(claims["sub"], claims["sid"], jti))
    return LoginOut(access_token=create_access_token(claims["sub"]), user=user_out(user))


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_origin)])
async def logout(response: Response, refresh_token: Annotated[str | None, Cookie()] = None) -> None:
    if refresh_token is not None:
        try:
            await sessions.revoke_session(decode_token(refresh_token, "refresh")["sid"])
        except TokenError:
            pass  # already invalid: nothing to revoke
    _clear_refresh_cookie(response)


@router.post("/auth/logout-all", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_origin)])
async def logout_all(user: CurrentUser, response: Response) -> None:
    await sessions.revoke_all_sessions(user["_id"])
    _clear_refresh_cookie(response)


@router.get("/me")
async def me(user: CurrentUser) -> UserOut:
    return user_out(user)
