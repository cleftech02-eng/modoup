"""Project lookup and submission handling."""

from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import Activity, Project, ProjectSubmission, User
from services.progress_service import award_xp


def get_project(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)

    if project is None or not project.is_published:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


def latest_submission(
    db: Session,
    user_id: int,
    project_id: int,
) -> ProjectSubmission | None:
    return (
        db.query(ProjectSubmission)
        .filter(
            ProjectSubmission.user_id == user_id,
            ProjectSubmission.project_id == project_id,
        )
        .order_by(ProjectSubmission.submitted_at.desc())
        .first()
    )


def submit_project(
    db: Session,
    user: User,
    project: Project,
    content: str,
    repository_url: str | None = None,
    live_url: str | None = None,
) -> tuple[ProjectSubmission, int]:
    """Record a project submission and pay its XP once."""
    submission = ProjectSubmission(
        user_id=user.id,
        project_id=project.id,
        content=content,
        repository_url=repository_url,
        live_url=live_url,
    )
    db.add(submission)

    db.add(Activity(
        user_id=user.id,
        type="project_submitted",
        message=f"{user.full_name} submitted the project '{project.title}'",
    ))

    xp_awarded = 0

    if project.xp_reward > 0:
        transaction = award_xp(
            db,
            user_id=user.id,
            amount=project.xp_reward,
            source_type="project",
            source_id=project.id,
        )

        if transaction is not None:
            xp_awarded = project.xp_reward

    db.flush()
    return submission, xp_awarded


def mark_submission_status(
    db: Session,
    submission: ProjectSubmission,
    status: str,
    score: int | None = None,
    feedback: str | None = None,
) -> ProjectSubmission:
    """Evaluation hook used by staff tooling; kept next to the data it writes."""
    submission.status = status
    submission.score = score
    submission.feedback = feedback
    submission.evaluated_at = datetime.now(timezone.utc)
    db.flush()
    return submission
