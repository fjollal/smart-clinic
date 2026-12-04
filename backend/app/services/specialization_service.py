
from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.specialization import Specialization
from app.schemas.specialization import (
    SpecializationCreate,
    SpecializationUpdate,
)


def get_specializations(
    db: Session
) -> list[Specialization]:

    statement = select(Specialization).order_by(
        func.lower(Specialization.name)
    )

    return list(db.scalars(statement).all())


def get_specialization_by_id(
    db: Session,
    specialization_id: int
) -> Specialization:

    specialization = db.get(
        Specialization,
        specialization_id
    )

    if specialization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Specialization not found"
        )

    return specialization


def create_specialization(
    db: Session,
    data: SpecializationCreate
) -> Specialization:

    existing = db.scalar(
        select(Specialization).where(
            func.lower(Specialization.name)
            == data.name.lower()
        )
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Specialization already exists"
        )

    specialization = Specialization(
        name=data.name,
        description=data.description
    )

    try:
        db.add(specialization)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Specialization already exists"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create specialization"
        )

    db.refresh(specialization)

    return specialization


def update_specialization(
    db: Session,
    specialization_id: int,
    data: SpecializationUpdate
) -> Specialization:

    specialization = get_specialization_by_id(
        db,
        specialization_id
    )

    existing = db.scalar(
        select(Specialization).where(
            func.lower(Specialization.name)
            == data.name.lower(),
            Specialization.id != specialization_id
        )
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Specialization already exists"
        )

    specialization.name = data.name
    specialization.description = data.description

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Specialization already exists"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update specialization"
        )

    db.refresh(specialization)

    return specialization
