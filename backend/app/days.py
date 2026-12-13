from datetime import UTC, date, datetime, time
from zoneinfo import ZoneInfo


def local_today(tz_name: str) -> date:
    """The user's calendar day right now. At 01:00 in Kathmandu (UTC+5:45) it's still yesterday in UTC."""
    return datetime.now(ZoneInfo(tz_name)).date()


def local_day_start_utc(tz_name: str) -> datetime:
    """Midnight of the user's today, expressed in UTC (for 'since the start of today' queries)."""
    tz = ZoneInfo(tz_name)
    return datetime.combine(local_today(tz_name), time.min, tzinfo=tz).astimezone(UTC)
