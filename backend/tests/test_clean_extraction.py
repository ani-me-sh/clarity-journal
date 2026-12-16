from bson import ObjectId

from app.llm.schemas import Extraction, HabitCheck, clean_extraction

WALK = {"_id": ObjectId(), "name": "Morning walk"}
READ = {"_id": ObjectId(), "name": "Read 20 minutes"}


def make(habits):
    return Extraction(
        summary=" A fine day. ",
        positives=["Walked", "  "],
        negatives=[],
        habits=habits,
        suggested_habits=[],
        concerns=[],
        mood=4,
    )


def test_unknown_and_duplicate_habit_ids_are_dropped_and_missing_ones_added():
    raw = make(
        [
            HabitCheck(habit_id=str(WALK["_id"]), status="kept", evidence="walked"),
            HabitCheck(habit_id=str(WALK["_id"]), status="broken", evidence="dup"),
            HabitCheck(habit_id="made-up-id", status="kept", evidence=""),
        ]
    )
    cleaned = clean_extraction(raw, [WALK, READ])
    by_id = {h["habit_id"]: h for h in cleaned["habits"]}
    assert set(by_id) == {str(WALK["_id"]), str(READ["_id"])}
    assert by_id[str(WALK["_id"])]["status"] == "kept"  # first answer wins
    assert by_id[str(READ["_id"])]["status"] == "not_mentioned"
    assert by_id[str(READ["_id"])]["name"] == "Read 20 minutes"


def test_blank_items_are_removed_and_text_trimmed():
    cleaned = clean_extraction(make([]), [WALK])
    assert cleaned["summary"] == "A fine day."
    assert cleaned["positives"] == ["Walked"]
