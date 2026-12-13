from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.auth.deps import CurrentUser
from app.days import local_today
from app.db import get_db
from app.ids import oid_or_404
from app.journals.models import (
    EntryIn,
    EntryOut,
    EntrySummary,
    entry_out,
    entry_summary,
)

router = APIRouter(prefix="/api/entries", tags=["entries"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_entry(body: EntryIn, user: CurrentUser) -> EntryOut:
    today = local_today(user["timezone"])
    entry_date = body.entry_date or today
    if entry_date > today:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Entry date can't be in the future")
    doc = {
        "user_id": user["_id"],
        "entry_date": entry_date.isoformat(),  # "YYYY-MM-DD" in the user's timezone; sorts like a date
        "text": body.text.strip(),
        "created_at": datetime.now(UTC),
        "analysis_status": "none",
    }
    result = await get_db().entries.insert_one(doc)
    doc["_id"] = result.inserted_id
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
