from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.auth.deps import CurrentUser
from app.auth.hashing import hash_password, verify_password
from app.auth.models import LoginIn, RegisterIn, TokenOut, UserOut, user_out
from app.auth.tokens import create_access_token
from app.db import get_db

router = APIRouter(prefix="/api", tags=["auth"])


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
async def login(body: LoginIn) -> TokenOut:
    user = await get_db().users.find_one({"email": body.email.lower()})
    if not verify_password(body.password, user["password_hash"] if user else None):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    return TokenOut(access_token=create_access_token(str(user["_id"])))


@router.get("/me")
async def me(user: CurrentUser) -> UserOut:
    return user_out(user)
