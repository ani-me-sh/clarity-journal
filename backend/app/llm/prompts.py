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
