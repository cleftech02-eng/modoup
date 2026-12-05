from fastapi import APIRouter, Depends, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from database import get_db
from services import communication_service

router = APIRouter(tags=["Email"])


@router.get("/email/unsubscribe", response_class=HTMLResponse)
def unsubscribe(token: str = Query(..., min_length=10), db: Session = Depends(get_db)):
    user = communication_service.unsubscribe_by_token(db, token)

    if user is None:
        body = "<h1>Unsubscribe link not found</h1><p>This link is invalid or has expired.</p>"
    else:
        body = (
            "<h1>You have been unsubscribed</h1>"
            "<p>Optional MODO UP announcements and learning reminders have been turned off. "
            "You can re-enable them in Settings.</p>"
        )

    return HTMLResponse(
        content=f"<!doctype html><html><body style='font-family:Arial,sans-serif;padding:24px;'>{body}</body></html>",
        status_code=200,
    )