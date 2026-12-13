from datetime import datetime

from pydantic import BaseModel, Field


class HabitIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)


class HabitPatch(BaseModel):
    # Both optional: send only what changes. active=false archives, active=true restores.
    name: str | None = Field(default=None, min_length=1, max_length=60)
    active: bool | None = None


class HabitOut(BaseModel):
    id: str
    name: str
    active: bool
    created_at: datetime


def habit_out(doc: dict) -> HabitOut:
    return HabitOut(id=str(doc["_id"]), name=doc["name"], active=doc["active"], created_at=doc["created_at"])
