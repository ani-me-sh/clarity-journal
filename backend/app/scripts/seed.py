"""Create (or reset) the demo account with fictional habits and entries.

Run from the repo root:  uv run --directory backend python -m app.scripts.seed --tz Asia/Kathmandu
"""
import argparse
import asyncio
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app import db
from app.auth.hashing import hash_password
from app.days import local_today
from app.scripts.sample_data import (
    DAYS_BACK,
    DEMO_EMAIL,
    DEMO_NAME,
    DEMO_PASSWORD,
    GAP_DAYS,
    HABITS,
    SAMPLES,
)


def plan_days(today):
    """Dates from oldest to newest (yesterday), skipping gaps, each paired with a sample.
    The newest day gets the last sample, so the most recent entries are always the same ones."""
    dates = [today - timedelta(days=n) for n in range(DAYS_BACK, 0, -1) if n not in GAP_DAYS]
    count = len(SAMPLES)
    return [(d, SAMPLES[(count - len(dates) + i) % count]) for i, d in enumerate(dates)]


async def reset_demo_user(database) -> None:
    old = await database.users.find_one({"email": DEMO_EMAIL})
    if old:
        for name in ("habits", "entries"):
            await database[name].delete_many({"user_id": old["_id"]})
        await database.users.delete_one({"_id": old["_id"]})


async def seed(tz: str) -> None:
    await db.connect()
    try:
        database = db.get_db()
        await db.ensure_indexes()
        await reset_demo_user(database)

        now = datetime.now(UTC)
        user = {
            "email": DEMO_EMAIL,
            "password_hash": hash_password(DEMO_PASSWORD),
            "display_name": DEMO_NAME,
            "timezone": tz,
            "created_at": now,
        }
        user_id = (await database.users.insert_one(user)).inserted_id

        for i, name in enumerate(HABITS.values()):
            await database.habits.insert_one(
                {"user_id": user_id, "name": name, "active": True, "created_at": now + timedelta(seconds=i)}
            )

        days = plan_days(local_today(tz))
        for day, sample in days:
            written_at = datetime.combine(day, time(21, 30), tzinfo=ZoneInfo(tz)).astimezone(UTC)
            await database.entries.insert_one(
                {
                    "user_id": user_id,
                    "entry_date": day.isoformat(),
                    "text": sample["text"],
                    "created_at": written_at,
                    "analysis_status": "none",
                }
            )
        print(f"[seed] {DEMO_EMAIL} / {DEMO_PASSWORD}: {len(HABITS)} habits, {len(days)} entries (tz {tz})")
    finally:
        await db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reset the demo account with fictional data.")
    parser.add_argument("--tz", default="UTC", help="IANA timezone for the demo user, e.g. Asia/Kathmandu")
    asyncio.run(seed(parser.parse_args().tz))
