from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from database import get_db
from routers import health as health_router


def _isolated_app(broken_db_override):
    app = FastAPI()
    app.include_router(health_router.router)
    app.dependency_overrides[get_db] = broken_db_override
    return app


def test_health_reports_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_does_not_expose_configuration(client):
    body = client.get("/health").text.lower()

    for leaked in (
        "database_url",
        "secret",
        "postgres",
        "password",
        "api_key",
        "supabase",
        "render",
        "traceback",
    ):
        assert leaked not in body


def test_health_is_liveness_only_and_ignores_the_database():
    """Liveness must answer even when the database dependency would blow up."""

    def broken_db():
        raise RuntimeError("database unreachable")
        yield  # pragma: no cover - keeps the dependency a generator

    with TestClient(_isolated_app(broken_db)) as isolated:
        response = isolated.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_reports_database_ok(client):
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_readiness_reports_degraded_when_database_fails():
    class BrokenSession:
        def execute(self, *args, **kwargs):
            raise SQLAlchemyError("connection refused: postgresql://user:secret@host/db")

        def close(self):
            pass

    def broken_db():
        yield BrokenSession()

    with TestClient(_isolated_app(broken_db)) as isolated:
        response = isolated.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "unavailable"}

    body = response.text.lower()

    for leaked in ("postgres", "secret", "user", "host"):
        assert leaked not in body
