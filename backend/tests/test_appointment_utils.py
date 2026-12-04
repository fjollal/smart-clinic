
import pytest

from datetime import datetime, timedelta, timezone

from app.utils.appointment_utils import (
    appointments_overlap,
)


BASE_TIME = datetime(
    2030, 1, 7, 9, 0,
    tzinfo=timezone.utc,
)


@pytest.mark.parametrize(
    "first_start,first_end,second_start,second_end,expected",
    [
        (0, 30, 0, 30, True),
        (0, 30, 15, 45, True),
        (15, 45, 0, 30, True),
        (0, 60, 15, 30, True),
        (15, 30, 0, 60, True),
        (0, 30, 30, 60, False),
        (30, 60, 0, 30, False),
        (0, 30, 60, 90, False),
        (60, 90, 0, 30, False),
        (0, 30, 29, 60, True),
    ],
)
def test_appointments_overlap(
    first_start,
    first_end,
    second_start,
    second_end,
    expected,
):
    result = appointments_overlap(
        BASE_TIME + timedelta(minutes=first_start),
        BASE_TIME + timedelta(minutes=first_end),
        BASE_TIME + timedelta(minutes=second_start),
        BASE_TIME + timedelta(minutes=second_end),
    )

    assert result is expected
