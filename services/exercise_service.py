"""Exercise lookup and submission handling.

Submissions are stored as data. Nothing is executed, so no student code can
reach the application server.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import Activity, Exercise, ExerciseSubmission, User
from services.progress_service import award_xp


def exercise_for_lesson(db: Session, lesson_id: int, exercise_id: int) -> Exercise:
    exercise = db.get(Exercise, exercise_id)



    if (
        exercise is None
        or exercise.lesson_id != lesson_id
        or not exercise.is_published
    ):
        raise HTTPException(status_code=404, detail="Exercise not found")

    return exercise


def latest_submission(
    db: Session,
    user_id: int,
    exercise_id: int,
) -> ExerciseSubmission | None:
    return (
        db.query(ExerciseSubmission)
        .filter(
            ExerciseSubmission.user_id == user_id,
            ExerciseSubmission.exercise_id == exercise_id,
        )
        .order_by(ExerciseSubmission.submitted_at.desc())
        .first()
    )


def submit_exercise(
    db: Session,
    user: User,
    exercise: Exercise,
    content: str,
    repository_url: str | None = None,
    language: str | None = None,
) -> tuple[ExerciseSubmission, int]:
    """Record a submission and pay the exercise's XP once."""
    submission = ExerciseSubmission(
        user_id=user.id,
        exercise_id=exercise.id,
        content=content,
        repository_url=repository_url,
        language=language or exercise.language,
    )
    db.add(submission)

    db.add(Activity(
        user_id=user.id,
        type="exercise_submitted",
        message=f"{user.full_name} submitted '{exercise.title}'",
    ))

    xp_awarded = 0

    if exercise.xp_reward > 0:
        transaction = award_xp(
            db,
            user_id=user.id,
            amount=exercise.xp_reward,
            source_type="exercise",
            source_id=exercise.id,
        )

        if transaction is not None:
            xp_awarded = exercise.xp_reward

    db.flush()
    return submission, xp_awarded
