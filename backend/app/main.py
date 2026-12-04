
from fastapi import FastAPI
from fastapi import Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import CORS_ORIGINS
from app.core.database import get_db
import app.models
from app.api.routes.auth import router as auth_router
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.routes.patient import router as patient_router
from app.api.routes.doctor import router as doctor_router
from app.api.routes.admin import router as admin_router
from app.api.routes.specializations import (
    router as specializations_router
)
from app.api.routes.doctors import (
    router as doctors_router
)
from app.api.routes.doctor_schedules import (
    router as doctor_schedules_router,
)
from app.api.routes.availability import (
    router as availability_router,
)

app = FastAPI(
    title="Smart Clinic API",
    description="Appointment Management System",
    version="1.0.0"
)

app.include_router(doctors_router)

app.include_router(doctor_schedules_router)

app.include_router(availability_router)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = [
        {
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors},
    )

app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "Welcome to Smart Clinic API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

app.include_router(patient_router)
app.include_router(doctor_router)
app.include_router(admin_router)
app.include_router(specializations_router)