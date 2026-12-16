from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.auth.deps import CurrentUser
from app.config import settings
from app.days import local_today
from app.db import get_db
from app.ids import oid_or_404
from app.jobs import queue
from app.journals.models import (
    EntryIn,
    EntryOut,
    EntrySummary,
    entry_out,
    entry_summary,
)

router = APIRouter(prefix="/api/entries", tags=["entries"])


async def check_daily_cap(user: dict) -> None:
    if await queue.count_today(user, "analyze_entry") >= settings.daily_analyses_per_user:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"Daily analysis limit reached ({settings.daily_analyses_per_user}). Try again tomorrow.",
        )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_entry(body: EntryIn, user: CurrentUser) -> EntryOut:
    today = local_today(user["timezone"])
    entry_date = body.entry_date or today
    if entry_date > today:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Entry date can't be in the future")
    await check_daily_cap(user)
    doc = {
        "user_id": user["_id"],
        "entry_date": entry_date.isoformat(),  # "YYYY-MM-DD" in the user's timezone; sorts like a date
        "text": body.text.strip(),
        "created_at": datetime.now(UTC),
        "analysis_status": "queued",
    }
    result = await get_db().entries.insert_one(doc)
    doc["_id"] = result.inserted_id
    # No LLM here: the worker picks this up. The response returns in milliseconds.
    await queue.enqueue("analyze_entry", user["_id"], doc["_id"])
    return entry_out(doc)


@router.post("/{entry_id}/analyze", status_code=status.HTTP_202_ACCEPTED)
async def reanalyze_entry(entry_id: str, user: CurrentUser) -> EntryOut:
    """Queue the analysis again, e.g. after it failed because Ollama wasn't running."""
    entries = get_db().entries
    doc = await entries.find_one({"_id": oid_or_404(entry_id), "user_id": user["_id"]})
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    if doc["analysis_status"] in ("queued", "running"):
        return entry_out(doc)
    await check_daily_cap(user)
    await entries.update_one({"_id": doc["_id"]}, {"$set": {"analysis_status": "queued", "analysis_error": None}})
    await queue.enqueue("analyze_entry", user["_id"], doc["_id"])
    doc.update(analysis_status="queued", analysis_error=None)
    return entry_out(doc)


@router.get("")
async def list_entries(
    user: CurrentUser,
    from_: Annotated[date | None, Query(alias="from")] = None,
    to: date | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[EntrySummary]:
    query: dict = {"user_id": user["_id"]}
    if from_ or to:
        query["entry_date"] = {}
        if from_:
            query["entry_date"]["$gte"] = from_.isoformat()
        if to:
            query["entry_date"]["$lte"] = to.isoformat()
    cursor = get_db().entries.find(query).sort([("entry_date", -1), ("created_at", -1)]).limit(limit)
    return [entry_summary(d) for d in await cursor.to_list()]


@router.get("/{entry_id}")
async def get_entry(entry_id: str, user: CurrentUser) -> EntryOut:
    doc = await get_db().entries.find_one({"_id": oid_or_404(entry_id), "user_id": user["_id"]})
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return entry_out(doc)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(entry_id: str, user: CurrentUser) -> Response:
    result = await get_db().entries.delete_one({"_id": oid_or_404(entry_id), "user_id": user["_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
