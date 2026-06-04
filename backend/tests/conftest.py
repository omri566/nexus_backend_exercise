import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from alembic import command
from alembic.config import Config
from app.core.config import get_settings

settings = get_settings()

if settings.test_database_url == settings.database_url:
    raise RuntimeError("TEST_DATABASE_URL must differ from DATABASE_URL")
if "test" not in settings.test_database_url.lower():
    raise RuntimeError("Refusing to run tests against a database without 'test' in its URL")

os.environ["ALEMBIC_DATABASE_URL"] = settings.test_database_url
alembic_config = Config("alembic.ini")
command.upgrade(alembic_config, "head")

test_engine = create_engine(settings.test_database_url, pool_pre_ping=True)
TestSessionLocal = sessionmaker(bind=test_engine, expire_on_commit=False)

from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402


def override_get_db():
    with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def clean_database():
    with test_engine.begin() as connection:
        connection.execute(text("TRUNCATE purchases, coupons, products CASCADE"))
    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def db_session() -> Session:
    with TestSessionLocal() as session:
        yield session
