"""The extraction contract. The LLM receives this as a JSON schema and must answer in exactly this shape."""
from typing import Literal

from pydantic import BaseModel, Field

HabitStatus = Literal["kept", "broken", "not_mentioned"]


class HabitCheck(BaseModel):
    habit_id: str = Field(description="The id of a habit from the given habit list.")
    status: HabitStatus
    evidence: str = Field(description="A few words from the entry that show the status. Empty if not mentioned.")


class Concern(BaseModel):
    text: str
    severity: Literal["low", "high"] = Field(
        description="high ONLY for a clear risk of harm to self or others. Everything else is low."
    )


class Extraction(BaseModel):
    # Every field is required (lists may be empty) so models can't silently skip one.
    summary: str = Field(description="2-4 plain sentences about the day. No advice.")
    positives: list[str] = Field(description="Good things that actually happened. Empty if none.")
    negatives: list[str] = Field(description="Hard or bad things that actually happened. Empty if none.")
    habits: list[HabitCheck] = Field(description="One item per habit in the given list.")
    suggested_habits: list[str] = Field(description="Small new habits the entry clearly points to. Usually empty.")
    concerns: list[Concern] = Field(description="Real worries stated in the entry. Usually empty.")
    mood: int | None = Field(ge=1, le=5, description="1 = very low, 5 = very good. null if unclear.")


def clean_extraction(extraction: Extraction, habits: list[dict]) -> dict:
    """Validate against the user's real habits: drop unknown ids and duplicates, fill in missing ones."""
    names = {str(h["_id"]): h["name"] for h in habits}
    checks: dict[str, dict] = {}
    for check in extraction.habits:
        if check.habit_id in names and check.habit_id not in checks:
            checks[check.habit_id] = {**check.model_dump(), "name": names[check.habit_id]}
    for habit_id, name in names.items():
        checks.setdefault(habit_id, {"habit_id": habit_id, "status": "not_mentioned", "evidence": "", "name": name})

    def tidy(items: list[str]) -> list[str]:
        return [item.strip() for item in items if item.strip()][:10]

    return {
        "summary": extraction.summary.strip(),
        "positives": tidy(extraction.positives),
        "negatives": tidy(extraction.negatives),
        "habits": list(checks.values()),
        "suggested_habits": tidy(extraction.suggested_habits),
        "concerns": [c.model_dump() for c in extraction.concerns if c.text.strip()][:5],
        "mood": extraction.mood,
    }
