
from sqlalchemy import (
    Column, Integer, String,
    Boolean, ForeignKey
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    specialization_id = Column(
        Integer,
        ForeignKey("specializations.id"),
        nullable=False
    )

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(30), nullable=True)
    bio = Column(String(1000), nullable=True)

    is_available = Column(
        Boolean,
        default=True,
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="doctor"
    )

    specialization = relationship(
        "Specialization",
        back_populates="doctors"
    )

    schedules = relationship(
        "DoctorSchedule",
        back_populates="doctor"
    )

    appointments = relationship(
        "Appointment",
        back_populates="doctor"
    )
