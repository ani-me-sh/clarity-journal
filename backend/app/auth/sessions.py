"""One sessions document per login. It remembers which refresh token generation (jti) is current."""
import hashlib
import logging
from datetime import UTC, datetime, timedelta
from typing import Literal

from bson import ObjectId

from app.auth.tokens import new_jti
from app.config import settings
from app.db import get_db

log = logging.getLogger("clarity")

RotateResult = Literal["ok", "missing", "reuse"]


def hash_jti(jti: str) -> str:
    # Store only a hash: a leaked sessions collection can't be turned back into tokens.
    return hashlib.sha256(jti.encode()).hexdigest()


def _expires_at(now: datetime) -> datetime:
    return now + timedelta(days=settings.refresh_token_days)


async def create_session(user_id: ObjectId, user_agent: str) -> tuple[str, str]:
    """Returns (session_id, jti) for the first refresh token of a new login."""
    now = datetime.now(UTC)
    jti = new_jti()
    result = await get_db().sessions.insert_one(
        {
            "user_id": user_id,
            "jti_hash": hash_jti(jti),
            "user_agent": user_agent[:200],
            "created_at": now,
            "last_used_at": now,
            "expires_at": _expires_at(now),  # TTL index deletes the document after this time
        }
    )
    return str(result.inserted_id), jti


async def rotate_session(session_id: str, user_id: ObjectId, presented_jti: str) -> tuple[RotateResult, str | None]:
    """Swap the current jti for a new one, atomically. An old jti means the token was copied: kill the session."""
    sessions = get_db().sessions
    now = datetime.now(UTC)
    jti = new_jti()
    sid = ObjectId(session_id)
    # Matches only if the presented jti is still the current one. Two requests with the same
    # token can't both win: the first changes jti_hash, so the second no longer matches.
    updated = await sessions.find_one_and_update(
        {"_id": sid, "user_id": user_id, "jti_hash": hash_jti(presented_jti)},
        {"$set": {"jti_hash": hash_jti(jti), "last_used_at": now, "expires_at": _expires_at(now)}},
    )
    if updated is not None:
        return "ok", jti
    if await sessions.find_one({"_id": sid, "user_id": user_id}) is None:
        return "missing", None
    await sessions.delete_one({"_id": sid})
    log.warning("[auth] refresh token reuse detected; session %s revoked", session_id)
    return "reuse", None


async def revoke_session(session_id: str) -> None:
    await get_db().sessions.delete_one({"_id": ObjectId(session_id)})


async def revoke_all_sessions(user_id: ObjectId) -> int:
    result = await get_db().sessions.delete_many({"user_id": user_id})
    return result.deleted_count
