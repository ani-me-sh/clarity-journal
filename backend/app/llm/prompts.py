EXTRACT_SYSTEM = """You read one private journal entry and extract what it says into the given JSON format.

Rules:
- Use only what the entry actually says. Include an item only if it is actually in the entry.
  Empty lists are correct, common answers. Never invent details.
- summary: 2-4 short, plain sentences describing the day. No advice.
- positives / negatives: short phrases (under 12 words each).
- habits: exactly one item per habit in the habit list, using its exact id.
  kept = the entry says it was done. broken = the entry says it was not done.
  not_mentioned = anything else. evidence = a few words from the entry, or "" if not mentioned.
- suggested_habits: only if the entry clearly points to one small, practical habit. Usually empty.
- concerns: only worries the writer states. severity "high" ONLY for a clear risk of harm to
  themselves or others; everything else is "low".
- mood: 1 (very low) to 5 (very good) when the entry makes it clear, otherwise null.
- No diagnoses, no clinical labels."""


def extract_messages(text: str, habits: list[dict]) -> list[tuple[str, str]]:
    habit_lines = "\n".join(f"- id: {h['_id']} | name: {h['name']}" for h in habits) or "(no habits)"
    human = f"Habit list:\n{habit_lines}\n\nJournal entry:\n<<<\n{text}\n>>>"
    return [("system", EXTRACT_SYSTEM), ("human", human)]


CONCERN_NOTE = "This sounds really heavy. You don't have to carry it alone, and talking to someone can help."

COACH_SYSTEM = """You are a journaling companion. Your tone is clear, direct and kind.
You are not a therapist: no diagnoses, no clinical words, no lecturing, no long disclaimers.
Write 2-3 short sentences of plain text (no lists, no headings). Speak to the writer as "you".
Base everything on the facts given; don't invent details."""

COACH_TASKS = {
    "encourage": "Point out one or two real positives from the day and why they matter. "
    "If there were few, acknowledge the effort of showing up and writing it down.",
    "habit_coach": "Some habits were broken. Pick the most important one and suggest one small, specific "
    "adjustment for tomorrow, based on what got in the way.",
    "obstacles": "Name the main obstacle behind the day's hard moments and give one concrete next step.",
}


def coach_messages(kind: str, extraction: dict) -> list[tuple[str, str]]:
    # The coach sees the extracted facts, not the raw journal: shorter prompts, less private text sent around.
    kept = [h["name"] for h in extraction["habits"] if h["status"] == "kept"]
    broken = [f"{h['name']} ({h['evidence']})" if h["evidence"] else h["name"] for h in extraction["habits"] if h["status"] == "broken"]
    facts = (
        f"Summary: {extraction['summary']}\n"
        f"Went well: {'; '.join(extraction['positives']) or 'nothing noted'}\n"
        f"Was hard: {'; '.join(extraction['negatives']) or 'nothing noted'}\n"
        f"Habits kept: {', '.join(kept) or 'none'}\n"
        f"Habits broken: {', '.join(broken) or 'none'}"
    )
    return [("system", COACH_SYSTEM), ("human", f"{COACH_TASKS[kind]}\n\nFacts about today:\n{facts}")]
