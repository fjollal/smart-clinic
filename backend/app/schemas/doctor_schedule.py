from datetime import date, datetime, time, timedelta

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


def validate_schedule_range(
    start_time: time,
    end_time: time,
    slot_duration_minutes: int,
) -> None:
    if end_time <= start_time:
        raise ValueError("End time must be after start time")

    schedule_duration = (
        datetime.combine(date.min, end_time)
        - datetime.combine(date.min, start_time)
    )

    if schedule_duration < timedelta(minutes=slot_duration_minutes):
        raise ValueError(
            "Schedule must be at least one appointment slot long"
        )


class DoctorScheduleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    slot_duration_minutes: int = Field(
        default=30,
        ge=15,
        le=120,
    )
    is_active: bool = True

    @model_validator(mode="after")
    def validate_range(self):
        validate_schedule_range(
            self.start_time,
            self.end_time,
            self.slot_duration_minutes,
        )
        return self


class DoctorScheduleUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    day_of_week: int | None = Field(
        default=None,
        ge=0,
        le=6,
    )
    start_time: time | None = None
    end_time: time | None = None
    slot_duration_minutes: int | None = Field(
        default=None,
        ge=15,
        le=120,
    )
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self


class DoctorScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor_id: int
    day_of_week: int
    start_time: time
    end_time: time
    slot_duration_minutes: int
    is_active: bool
