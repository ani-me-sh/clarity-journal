"""The 'analyze_entry' job: runs in the worker, never inside a request."""
from bson import ObjectId

from app.config import settings
from app.db import get_db
from app.llm.extract import extract


async def run(job: dict) -> None:
    db = get_db()
    entry = await db.entries.find_one({"_id": job["ref_id"], "user_id": job["user_id"]})
    if entry is None:
        return  # deleted while it waited in the queue: nothing to do
    habits = await db.habits.find({"user_id": job["user_id"], "active": True}).to_list()
    result = await extract(entry["text"], habits)
    await db.entries.update_one(
        {"_id": entry["_id"]},
        {
            "$set": {
                "analysis_status": "done",
                "analysis": result,
                "analysis_error": None,
                "provider": "local",
                "model": settings.llm_extract_model,
            }
        },
    )


async def set_status(entry_id: ObjectId, status: str, error: str | None) -> None:
    await get_db().entries.update_one(
        {"_id": entry_id}, {"$set": {"analysis_status": status, "analysis_error": error}}
    )
