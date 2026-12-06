from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.core.config import settings


def utc_now() -> datetime:
    """DB 에는 timezone 정보 없는 UTC 시간으로 저장한다 (SQLite/MySQL 동일하게 동작)."""
    return datetime.now(UTC).replace(tzinfo=None)


def today_range_utc() -> tuple[datetime, datetime]:
    """설정된 시간대 기준 '오늘' 의 시작/끝을 naive UTC 로 반환한다. [start, end)"""
    tz = ZoneInfo(settings.TIMEZONE)
    today = datetime.now(tz).date()
    start_local = datetime.combine(today, time.min, tzinfo=tz)
    end_local = start_local + timedelta(days=1)
    return (
        start_local.astimezone(UTC).replace(tzinfo=None),
        end_local.astimezone(UTC).replace(tzinfo=None),
    )
