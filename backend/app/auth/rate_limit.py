"""Login attempts per email + IP, counted in Mongo. A TTL index deletes each counter after the window."""
from datetime import UTC, datetime, timedelta

from app.db import get_db

MAX_FAILURES = 5
WINDOW = timedelta(minutes=15)


def _key(email: str, ip: str) -> str:
    return f"{email.lower()}|{ip}"


async def is_blocked(email: str, ip: str) -> bool:
    doc = await get_db().login_attempts.find_one({"_id": _key(email, ip)})
    return doc is not None and doc["count"] >= MAX_FAILURES


async def record_failure(email: str, ip: str) -> None:
    # Upsert: the first failure creates the counter (and its expiry), later ones increment it.
    await get_db().login_attempts.update_one(
        {"_id": _key(email, ip)},
        {"$inc": {"count": 1}, "$setOnInsert": {"expires_at": datetime.now(UTC) + WINDOW}},
        upsert=True,
    )


async def clear_failures(email: str, ip: str) -> None:
    await get_db().login_attempts.delete_one({"_id": _key(email, ip)})
