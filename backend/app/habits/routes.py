from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from pymongo import ReturnDocument

from app.auth.deps import CurrentUser
from app.db import get_db
from app.habits.models import HabitIn, HabitOut, HabitPatch, habit_out
from app.ids import oid_or_404

router = APIRouter(prefix="/api/habits", tags=["habits"])


@router.get("")
async def list_habits(user: CurrentUser, include_archived: bool = False) -> list[HabitOut]:
    query = {"user_id": user["_id"]}
    if not include_archived:
        query["active"] = True
    docs = await get_db().habits.find(query).sort("created_at", 1).to_list()
    return [habit_out(d) for d in docs]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_habit(body: HabitIn, user: CurrentUser) -> HabitOut:
    doc = {"user_id": user["_id"], "name": body.name.strip(), "active": True, "created_at": datetime.now(UTC)}
    result = await get_db().habits.insert_one(doc)
    doc["_id"] = result.inserted_id
    return habit_out(doc)


@router.patch("/{habit_id}")
async def update_habit(habit_id: str, body: HabitPatch, user: CurrentUser) -> HabitOut:
    changes = body.model_dump(exclude_none=True)
    if "name" in changes:
        changes["name"] = changes["name"].strip()
    # Filtering by user_id too means another user's habit simply isn't found → 404.
    doc = await get_db().habits.find_one_and_update(
        {"_id": oid_or_404(habit_id), "user_id": user["_id"]},
        {"$set": changes},
        return_document=ReturnDocument.AFTER,
    )
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Habit not found")
    return habit_out(doc)
