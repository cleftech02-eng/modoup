from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from database import get_db
from model import User
from schemes.project import ProjectOut, ProjectSubmissionIn, ProjectSubmissionOut
from services import badge_service, project_service

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("/{project_id}", response_model=ProjectOut)
def project_detail(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """A project's brief, with this student's latest submission state."""
    project = project_service.get_project(db, project_id)
    submission = project_service.latest_submission(
        db, current_user.id, project.id
    )

    item = ProjectOut.model_validate(project)
    item.submitted = submission is not None
    item.submission_status = submission.status if submission else None
    item.score = submission.score if submission else None

    return item


@router.post("/{project_id}/submit", response_model=ProjectSubmissionOut)
def submit_project(
    project_id: int,
    data: ProjectSubmissionIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit project work. Resubmitting never pays XP twice."""
    project = project_service.get_project(db, project_id)

    submission, xp_awarded = project_service.submit_project(
        db,
        current_user,
        project,
        content=data.content,
        repository_url=data.repository_url,
        live_url=data.live_url,
    )

    badge_service.evaluate_and_award(db, current_user)

    db.commit()
    db.refresh(submission)

    out = ProjectSubmissionOut.model_validate(submission)
    out.xp_awarded = xp_awarded

    return out
