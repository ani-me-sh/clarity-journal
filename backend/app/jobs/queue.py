"""A job queue stored in MongoDB. Request handlers enqueue; the single worker claims and runs."""
from datetime import UTC, datetime, timedelta

from bson import ObjectId
from pymongo import ReturnDocument

from app.days import local_day_start_utc
from app.db import get_db

MAX_ATTEMPTS = 3
BASE_DELAY_SECONDS = 15  # retries wait 15 s, then 30 s


async def enqueue(kind: str, user_id: ObjectId, ref_id: ObjectId) -> ObjectId:
    now = datetime.now(UTC)
    result = await get_db().jobs.insert_one(
        {
            "kind": kind,  # "analyze_entry" | "insights"
            "user_id": user_id,
            "ref_id": ref_id,  # the entry (or insight) this job works on
            "status": "queued",
            "attempts": 0,
            "next_run_at": now,
            "last_error": None,
            "created_at": now,
            "updated_at": now,
        }
    )
    return result.inserted_id


async def claim_next() -> dict | None:
    """Atomically flip the oldest due job from queued to running and return it.
    Because the find and the update are one operation, two workers could never grab the same job."""
    now = datetime.now(UTC)
    return await get_db().jobs.find_one_and_update(
        {"status": "queued", "next_run_at": {"$lte": now}},
        {"$set": {"status": "running", "updated_at": now}, "$inc": {"attempts": 1}},
        sort=[("next_run_at", 1)],
        return_document=ReturnDocument.AFTER,
    )


async def finish(job: dict) -> None:
    await get_db().jobs.update_one(
        {"_id": job["_id"]}, {"$set": {"status": "done", "last_error": None, "updated_at": datetime.now(UTC)}}
    )


async def retry_or_fail(job: dict, error: str, retryable: bool) -> str:
    """Re-queue with exponential backoff, or give up. Returns the job's new status."""
    now = datetime.now(UTC)
    if retryable and job["attempts"] < MAX_ATTEMPTS:
        delay = BASE_DELAY_SECONDS * 2 ** (job["attempts"] - 1)
        changes = {"status": "queued", "next_run_at": now + timedelta(seconds=delay)}
    else:
        changes = {"status": "failed"}
    await get_db().jobs.update_one({"_id": job["_id"]}, {"$set": {**changes, "last_error": error, "updated_at": now}})
    return changes["status"]


async def requeue_stuck() -> int:
    """A job still 'running' at startup was interrupted (crash, reload). Put it back in the queue."""
    now = datetime.now(UTC)
    result = await get_db().jobs.update_many(
        {"status": "running"}, {"$set": {"status": "queued", "next_run_at": now, "updated_at": now}}
    )
    return result.modified_count


async def count_today(user: dict, kind: str) -> int:
    since = local_day_start_utc(user["timezone"])
    return await get_db().jobs.count_documents({"user_id": user["_id"], "kind": kind, "created_at": {"$gte": since}})
