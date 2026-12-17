"""The 'analyze_entry' job: runs in the worker, never inside a request."""
from bson import ObjectId

from app.db import get_db
from app.llm.graph import analyze
from app.llm.providers import pick_provider


def provider_label(nodes: list[dict]) -> str:
    """'local', 'gemini', or 'gemini+local' when a fallback happened mid-analysis."""
    used = sorted({n["provider"] for n in nodes if n["provider"] != "none"})
    return "+".join(used) or "none"


async def run(job: dict) -> None:
    db = get_db()
    entry = await db.entries.find_one({"_id": job["ref_id"], "user_id": job["user_id"]})
    user = await db.users.find_one({"_id": job["user_id"]})
    if entry is None or user is None:
        return  # deleted while it waited in the queue: nothing to do
    habits = await db.habits.find({"user_id": job["user_id"], "active": True}).to_list()
    result = await analyze(entry["text"], habits, pick_provider(user))
    await db.entries.update_one(
        {"_id": entry["_id"]},
        {
            "$set": {
                "analysis_status": "done",
                "analysis": result,
                "analysis_error": None,
                "provider": provider_label(result["nodes"]),
                "model": result["nodes"][0]["model"],  # the extractor's model
            }
        },
    )


async def set_status(entry_id: ObjectId, status: str, error: str | None) -> None:
    await get_db().entries.update_one(
        {"_id": entry_id}, {"$set": {"analysis_status": status, "analysis_error": error}}
    )
