from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from database import get_db
from model import User
from schemes.project import ProjectOut
from schemes.track import TrackDetailOut, TrackProgressOut, TrackSummary
from services import project_service, track_service

router = APIRouter(prefix="/learning-tracks", tags=["Learning Tracks"])


@router.get("", response_model=list[TrackSummary])
def list_learning_tracks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Every published track with this student's progress."""
    return [
        track_service.track_summary(db, current_user.id, track)
        for track in track_service.list_tracks(db)
    ]


@router.get("/{track_id}", response_model=TrackDetailOut)
def learning_track_detail(
    track_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Track detail: ordered modules, their lessons, states and projects."""
    track = track_service.get_track(db, track_id)

    return track_service.track_detail(db, current_user.id, track)


@router.get("/{track_id}/progress", response_model=TrackProgressOut)
def learning_track_progress(
    track_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    track = track_service.get_track(db, track_id)

    return track_service.track_progress(db, current_user.id, track)


@router.get("/{track_id}/projects", response_model=list[ProjectOut])
def learning_track_projects(
    track_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Module projects and the final project of a track."""
    track = track_service.get_track(db, track_id)
    projects = sorted(track.projects, key=lambda p: (p.order_index, p.id))

    payload = []

    for project in projects:
        if not project.is_published:
            continue

        submission = project_service.latest_submission(
            db, current_user.id, project.id
        )
        item = ProjectOut.model_validate(project)
        item.submitted = submission is not None
        item.submission_status = submission.status if submission else None
        item.score = submission.score if submission else None
        payload.append(item)

    return payload
