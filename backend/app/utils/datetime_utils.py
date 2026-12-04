
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from app.core.config import CLINIC_TIMEZONE


CLINIC_TZ = ZoneInfo(CLINIC_TIMEZONE)


def get_clinic_now() -> datetime:
    return datetime.now(CLINIC_TZ)


def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_clinic_timezone(value: datetime) -> datetime:
    return value.astimezone(CLINIC_TZ)


def to_utc(value: datetime) -> datetime:
    return value.astimezone(timezone.utc)
