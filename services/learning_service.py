"""Read-side authority for the practical lesson experience.

Access rules are not re-implemented here: a lesson's state still comes from
``services.realm_service.compute_node_states``, so the new lesson screen can
never unlock something the realm map considers locked.
"""

from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import (
    ContentProgress,
    Exercise,
    ExerciseSubmission,
    Lesson,
    LessonContent,
    Quiz,
    QuizAttempt,
    Realm,
    TrackModule,
    User,
)
from services.realm_service import (
    LOCKED,
    completed_lesson_ids,
    compute_node_states,
    ordered_lessons,
    realm_lock_reason,
)


MAX_ACTIVITIES = 200


def get_lesson(db: Session, lesson_id: int) -> Lesson:
    lesson = db.get(Lesson, lesson_id)

    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    return lesson


def lesson_state(db: Session, user: User, lesson: Lesson) -> str:
    """The backend-decided state of one lesson for one player."""
    realm = db.get(Realm, lesson.realm_id)

    if realm is None:
        return LOCKED

    completed_ids = completed_lesson_ids(db, user.id)
    unlocked = realm_lock_reason(db, realm, completed_ids) is None

    for node, state in compute_node_states(
        ordered_lessons(db, realm.id),
        completed_ids,
        realm_unlocked=unlocked,
    ):
        if node.id == lesson.id:
            return state

    return LOCKED


def lesson_access(db: Session, user: User, lesson_id: int) -> tuple[Lesson, str]:
    """Load a lesson and refuse it when it is unpublished or locked.

    Locked content is never delivered, matching ``GET /lessons`` which sends
    an empty body for locked lessons. A lesson inside a learning phase also
    waits for the previous phase's examination and practical project.
    """
    lesson = get_lesson(db, lesson_id)

    if not lesson.is_published:
        raise HTTPException(status_code=404, detail="Lesson not found")


    from services.phase_service import phase_unlock_reason

    if lesson.module_id is not None:
        module = db.get(TrackModule, lesson.module_id)

        if module is not None and phase_unlock_reason(db, user.id, module) is not None:
            raise HTTPException(
                status_code=403, detail="Complete the previous phase first"
            )

    state = lesson_state(db, user, lesson)

    if state == LOCKED:
        raise HTTPException(status_code=403, detail="Lesson is locked")

    return lesson, state


def published_quizzes(db: Session, lesson_id: int) -> list[Quiz]:
    return (
        db.query(Quiz)
        .filter(Quiz.lesson_id == lesson_id, Quiz.is_published.is_(True))
        .order_by(Quiz.order_index)
        .all()
    )


def published_exercises(db: Session, lesson_id: int) -> list[Exercise]:
    return (
        db.query(Exercise)
        .filter(
            Exercise.lesson_id == lesson_id,
            Exercise.is_published.is_(True),
        )
        .order_by(Exercise.order_index)
        .all()
    )


def submitted_exercise_ids(
    db: Session, user_id: int, exercise_ids: list[int]
) -> set[int]:
    if not exercise_ids:
        return set()

    rows = (
        db.query(ExerciseSubmission.exercise_id)
        .filter(
            ExerciseSubmission.user_id == user_id,
            ExerciseSubmission.exercise_id.in_(exercise_ids),
        )
        .distinct()
        .all()
    )
    return {row[0] for row in rows}


def lesson_requirements(db: Session, user_id: int, lesson: Lesson) -> dict:
    """Whether the student has met this lesson's configured requirements.

    A requirement only exists when the lesson actually has the matching
    published activity. Lessons without quizzes or exercises therefore keep
    completing exactly as before.
    """
    quizzes = published_quizzes(db, lesson.id)
    exercises = published_exercises(db, lesson.id)

    quiz_required = bool(quizzes) and lesson.require_quiz_pass
    quiz_passed = False

    if quizzes:
        quiz_passed = (
            db.query(QuizAttempt.id)
            .filter(
                QuizAttempt.user_id == user_id,
                QuizAttempt.quiz_id.in_([quiz.id for quiz in quizzes]),
                QuizAttempt.passed.is_(True),
            )
            .first()
            is not None
        )

    submitted = submitted_exercise_ids(
        db, user_id, [exercise.id for exercise in exercises]
    )

    exercises_required = (
        len(exercises) if lesson.require_exercise_submission else 0
    )
    exercises_submitted = len(
        [exercise for exercise in exercises if exercise.id in submitted]
    )

    missing: list[str] = []

    if quiz_required and not quiz_passed:
        missing.append("quiz")

    if lesson.require_exercise_submission:
        missing.extend(
            f"exercise:{exercise.title}"
            for exercise in exercises
            if exercise.id not in submitted
        )

    return {
        "quiz_required": quiz_required,
        "quiz_passed": quiz_passed,
        "exercises_required": exercises_required,
        "exercises_submitted": exercises_submitted,
        "can_complete": not missing,
        "missing": missing,
    }


def serialize_activities(db: Session, lesson: Lesson) -> list[dict]:
    """Ordered, typed activity payloads for the lesson screen."""
    activities: list[dict] = []

    contents = (
        db.query(LessonContent)
        .filter(
            LessonContent.lesson_id == lesson.id,
            LessonContent.is_published.is_(True),
        )
        .order_by(LessonContent.order_index, LessonContent.id)
        .limit(MAX_ACTIVITIES)
        .all()
    )

    for content in contents:
        base = {
            "id": content.id,
            "order_index": content.order_index,
            "title": content.title,
            "description": content.description,
            "duration_seconds": content.duration_seconds,
        }

        if content.content_type == "text":
            activities.append({
                **base,
                "type": "text",
                "content": content.body or "",
            })

        elif content.content_type == "video":
            activities.append({
                **base,
                "type": "video",
                "video_url": content.video_url or content.media_url,
                "captions_url": content.captions_url,
                "poster_url": content.media_url if content.video_url else None,
            })

        elif content.content_type == "image":
            activities.append({
                **base,
                "type": "image",
                "image_url": content.media_url,
                "alt_text": content.alt_text,
            })

        elif content.content_type == "code":
            activities.append({
                **base,
                "type": "code",
                "language": content.language,
                "code": content.code or "",
                "explanation": content.body,
                "expected_output": content.expected_output,
            })

        elif content.content_type == "quiz":
            quiz = content.quiz

            if quiz is None or not quiz.is_published:
                continue

            activities.append({
                **base,
                "type": "quiz",
                "title": base["title"] or quiz.title,
                "quiz_id": quiz.id,
                "question_count": len(quiz.questions),
                "passing_score": quiz.passing_score,
                "xp_reward": quiz.xp_reward,
            })

        elif content.content_type == "exercise":
            exercise = content.exercise

            if exercise is None or not exercise.is_published:
                continue

            activities.append({
                **base,
                "type": "exercise",
                "title": base["title"] or exercise.title,
                "exercise_id": exercise.id,
                "language": exercise.language,
                "max_score": exercise.max_score,
                "xp_reward": exercise.xp_reward,
            })

        elif content.content_type == "project":
            project = content.project

            if project is None or not project.is_published:
                continue

            activities.append({
                **base,
                "type": "project",
                "title": base["title"] or project.title,
                "project_id": project.id,
                "is_final": project.is_final,
                "xp_reward": project.xp_reward,
            })



    if not activities and lesson.content:
        activities.append({
            "id": 0,
            "order_index": 0,
            "type": "text",
            "title": lesson.title,
            "description": None,
            "duration_seconds": None,
            "content": lesson.content,
        })

    return activities


def lesson_progress(db: Session, user: User, lesson: Lesson, state: str) -> dict:
    """Per-student lesson state: contents, attempts, submissions, requirements."""
    contents = (
        db.query(LessonContent)
        .filter(LessonContent.lesson_id == lesson.id)
        .order_by(LessonContent.order_index)
        .all()
    )

    progress_rows: list[ContentProgress] = []

    if contents:
        progress_rows = (
            db.query(ContentProgress)
            .filter(
                ContentProgress.user_id == user.id,
                ContentProgress.content_id.in_([c.id for c in contents]),
            )
            .all()
        )

    completed_content_ids = [
        row.content_id for row in progress_rows if row.status == "completed"
    ]

    quiz_summaries = []
    for quiz in published_quizzes(db, lesson.id):
        attempts = (
            db.query(QuizAttempt)
            .filter(
                QuizAttempt.user_id == user.id,
                QuizAttempt.quiz_id == quiz.id,
            )
            .order_by(QuizAttempt.submitted_at.desc())
            .all()
        )
        best = max(attempts, key=lambda a: a.percentage, default=None)

        quiz_summaries.append({
            "quiz_id": quiz.id,
            "title": quiz.title,
            "best_score": best.score if best else None,
            "best_percentage": best.percentage if best else None,
            "passed": any(attempt.passed for attempt in attempts),
            "attempts": len(attempts),
        })

    exercise_summaries = []
    for exercise in published_exercises(db, lesson.id):
        submissions = (
            db.query(ExerciseSubmission)
            .filter(
                ExerciseSubmission.user_id == user.id,
                ExerciseSubmission.exercise_id == exercise.id,
            )
            .order_by(ExerciseSubmission.submitted_at.desc())
            .all()
        )
        latest = submissions[0] if submissions else None

        exercise_summaries.append({
            "exercise_id": exercise.id,
            "title": exercise.title,
            "submitted": latest is not None,
            "status": latest.status if latest else None,
            "score": latest.score if latest else None,
            "submissions": len(submissions),
        })

    return {
        "lesson_id": lesson.id,
        "state": state,
        "completed": state == "completed",
        "completed_content_ids": completed_content_ids,
        "content_progress": sorted(
            progress_rows, key=lambda row: row.content_id
        ),
        "quizzes": quiz_summaries,
        "exercises": exercise_summaries,
        "requirements": lesson_requirements(db, user.id, lesson),
    }


def record_content_progress(
    db: Session,
    user: User,
    content: LessonContent,
    status: str,
    progress_seconds: int | None,
) -> ContentProgress:
    """Upsert watch/read state for one activity.

    Status only moves forward (``viewed`` → ``completed``), and watched
    seconds only grow, so a late request cannot erase real progress.
    """
    row = (
        db.query(ContentProgress)
        .filter(
            ContentProgress.user_id == user.id,
            ContentProgress.content_id == content.id,
        )
        .first()
    )

    now = datetime.now(timezone.utc)

    if row is None:
        row = ContentProgress(
            user_id=user.id,
            content_id=content.id,
            status=status,
            progress_seconds=progress_seconds or 0,
            completed_at=now if status == "completed" else None,
        )
        db.add(row)
        return row

    if progress_seconds is not None:
        row.progress_seconds = max(row.progress_seconds, progress_seconds)

    if status == "completed" and row.status != "completed":
        row.status = "completed"
        row.completed_at = now

    row.updated_at = now
    return row
