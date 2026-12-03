
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

import app.models

from app.main import app
from app.core.config import (
    DATABASE_URL,
    TEST_DATABASE_URL,
)
from app.core.database import Base, get_db


@pytest.fixture(scope="session")
def test_engine():

    if not TEST_DATABASE_URL:
        raise RuntimeError(
            "TEST_DATABASE_URL is not configured"
        )

    test_url = make_url(TEST_DATABASE_URL)
    dev_url = make_url(DATABASE_URL)

    if (
        test_url.database != "smart_clinic_test"
        or test_url.database == dev_url.database
    ):
        raise RuntimeError(
            "Tests must use a dedicated test database"
        )

    engine = create_engine(TEST_DATABASE_URL)

    yield engine

    engine.dispose()


@pytest.fixture()
def db_session(test_engine):

    Base.metadata.create_all(bind=test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
    )

    db = TestingSessionLocal()

    try:
        yield db

    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
