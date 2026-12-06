"""Health and readiness probes.

``/health`` is a liveness check: it answers as long as the process is up and
never touches the database or any third-party service. ``/health/ready`` is a
readiness check that verifies the database answers a trivial query, so an
unavailable database is visible without making the liveness probe fail.

Neither endpoint returns configuration, connection strings, hostnames or
exception details.
"""

import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():
    """Liveness: the application process is running and serving requests."""

    return {"status": "ok"}


@router.get("/health/ready")
def readiness(db: Session = Depends(get_db)):
    """Readiness: the database accepts a trivial query."""

    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.warning("health_readiness_database_unavailable")
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "database": "unavailable"},
        )

    return {"status": "ok", "database": "ok"}
