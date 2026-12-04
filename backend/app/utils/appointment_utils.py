
from datetime import datetime


def appointments_overlap(
    first_start: datetime,
    first_end: datetime,
    second_start: datetime,
    second_end: datetime,
) -> bool:

    return (
        first_start < second_end
        and first_end > second_start
    )
