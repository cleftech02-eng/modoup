
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from auth.jwt import create_access_token
from auth.password import hash_password
from config import get_settings
from database import Base, get_db
import model
from main import app

_settings = get_settings()
_TEST_DATABASE_URL = _settings.TEST_DATABASE_URL.strip()

if not _TEST_DATABASE_URL:
    pytest.skip(
        "TEST_DATABASE_URL is not configured; skipping the database-backed suite.",
        allow_module_level=True,
    )

if _TEST_DATABASE_URL == _settings.DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL must not be the application database."
    )


@pytest.fixture(scope="session")
def engine():
    """Create the schema once for the whole session and drop it afterwards."""
    test_engine = create_engine(_TEST_DATABASE_URL, pool_pre_ping=True)

    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)

    yield test_engine

    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


@pytest.fixture
def db_session(engine):
    """A session joined to an outer transaction that is always rolled back.

    Commits inside the application become savepoint releases, so endpoints can
    call db.commit() freely while the test still leaves no trace.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    """TestClient wired to the transactional session."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app, client=("127.0.0.1", 50000)) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def make_user(db_session):
    """Factory for a verified local user."""

    def _make_user(
        email="player@example.com",
        password="Password123!",
        is_verified=True,
        **overrides,
    ):
        user = model.User(
            full_name=overrides.pop("full_name", "Player One"),
            email=email,
            password_hash=hash_password(password),
            is_verified=is_verified,
            auth_provider="local",
            hp=overrides.pop("hp", 100),
            level=overrides.pop("level", 1),
            **overrides,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return _make_user


@pytest.fixture
def auth_headers():
    """Build an Authorization header for a user without going through login."""

    def _auth_headers(user):
        return {"Authorization": f"Bearer {create_access_token(user.id)}"}

    return _auth_headers
