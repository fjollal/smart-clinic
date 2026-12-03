
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Specialization(Base):
    __tablename__ = "specializations"

    id = Column(Integer, primary_key=True)

    name = Column(
        String(100),
        unique=True,
        nullable=False
    )

    description = Column(
        String(500),
        nullable=True
    )

    doctors = relationship(
        "Doctor",
        back_populates="specialization"
    )
