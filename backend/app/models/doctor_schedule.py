
from sqlalchemy import (
    Column,
    Integer,
    Time,
    Boolean,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class DoctorSchedule(Base):
    __tablename__ = "doctor_schedules"

    __table_args__ = (
        CheckConstraint(
            "day_of_week >= 0 AND day_of_week <= 6",
            name="ck_schedule_day_of_week",
        ),
        CheckConstraint(
            "end_time > start_time",
            name="ck_schedule_time_range",
        ),
        CheckConstraint(
            "slot_duration_minutes >= 15 "
            "AND slot_duration_minutes <= 120",
            name="ck_schedule_slot_duration",
        ),
        UniqueConstraint(
            "doctor_id",
            "day_of_week",
            name="uq_doctor_schedule_day",
        ),
    )

    id = Column(Integer, primary_key=True)

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.id"),
        nullable=False,
        index=True,
    )

    day_of_week = Column(
        Integer,
        nullable=False,
    )

    start_time = Column(
        Time,
        nullable=False,
    )

    end_time = Column(
        Time,
        nullable=False,
    )

    slot_duration_minutes = Column(
        Integer,
        default=30,
        server_default="30",
        nullable=False,
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
    )

    doctor = relationship(
        "Doctor",
        back_populates="schedules",
    )
