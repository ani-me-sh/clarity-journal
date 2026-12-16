from datetime import date, datetime

from pydantic import BaseModel, Field


class EntryIn(BaseModel):
    text: str = Field(min_length=1, max_length=10_000)
    entry_date: date | None = None  # defaults to the user's local today


class EntrySummary(BaseModel):
    id: str
    entry_date: str
    preview: str
    created_at: datetime
    analysis_status: str


class EntryOut(BaseModel):
    id: str
    entry_date: str
    text: str
    created_at: datetime
    analysis_status: str
    analysis: dict | None = None  # validated by llm/schemas.py before it was stored
    analysis_error: str | None = None
    provider: str | None = None
    model: str | None = None


def entry_summary(doc: dict) -> EntrySummary:
    text = doc["text"]
    preview = text if len(text) <= 140 else text[:140].rsplit(" ", 1)[0] + "…"
    return EntrySummary(
        id=str(doc["_id"]),
        entry_date=doc["entry_date"],
        preview=preview,
        created_at=doc["created_at"],
        analysis_status=doc["analysis_status"],
    )


def entry_out(doc: dict) -> EntryOut:
    return EntryOut(
        id=str(doc["_id"]),
        entry_date=doc["entry_date"],
        text=doc["text"],
        created_at=doc["created_at"],
        analysis_status=doc["analysis_status"],
        analysis=doc.get("analysis"),
        analysis_error=doc.get("analysis_error"),
        provider=doc.get("provider"),
        model=doc.get("model"),
    )
