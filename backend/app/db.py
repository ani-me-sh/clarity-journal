import logging

from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import PyMongoError

from app.config import settings

log = logging.getLogger("clarity")

# One client per process: it owns a connection pool that every request shares.
_client: AsyncMongoClient | None = None


async def connect() -> None:
    global _client
    _client = AsyncMongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000, tz_aware=True)
    try:
        await _client.admin.command("ping")
    except PyMongoError as exc:
        await _client.close()
        _client = None
        reason = str(exc).split(",")[0][:150]
        raise RuntimeError(
            f"[db] Cannot reach MongoDB ({exc.__class__.__name__}: {reason}). "
            "Check MONGODB_URI, the DB user's password and Atlas Network Access."
        ) from None
    log.info("[db] connected to database '%s'", settings.mongodb_db)


async def close() -> None:
    if _client is not None:
        await _client.close()


def get_db() -> AsyncDatabase:
    if _client is None:
        raise RuntimeError("[db] not connected")
    return _client[settings.mongodb_db]


async def ensure_indexes() -> None:
    # Idempotent: creating an index that already exists is a no-op.
    db = get_db()
    await db.users.create_index("email", unique=True)
    await db.habits.create_index([("user_id", 1), ("created_at", 1)])
    # Serves "this user's entries, newest day first" and date-range filters.
    await db.entries.create_index([("user_id", 1), ("entry_date", -1)])
    # TTL indexes: Mongo deletes a document once its expires_at is in the past (checked about every 60 s).
    await db.sessions.create_index("expires_at", expireAfterSeconds=0)
    await db.sessions.create_index("user_id")
    await db.login_attempts.create_index("expires_at", expireAfterSeconds=0)
    # The worker's "oldest due queued job" query, and the per-user daily cap count.
    await db.jobs.create_index([("status", 1), ("next_run_at", 1)])
    await db.jobs.create_index([("user_id", 1), ("kind", 1), ("created_at", 1)])


async def ping() -> bool:
    try:
        await get_db().command("ping")
        return True
    except (PyMongoError, RuntimeError):
        return False
