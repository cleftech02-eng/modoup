from sqlalchemy.orm import Session
from model import (
    Exercise,
    ExerciseSubmission,
    Lesson,
    LearningTrack,
    Project,
    ProjectSubmission,
    Quiz,
    QuizAttempt,
    TrackModule,
)
from services.realm_service import completed_lesson_ids
EXAM_PASSING_SCORE = 75
def track_modules(db: Session, track_id: int) -> list[TrackModule]:
    return (
        db.query(TrackModule)
        .filter(TrackModule.track_id == track_id)
        .order_by(TrackModule.order_index, TrackModule.id)
        .all()
    )


def module_lessons(db: Session, module_id: int) -> list[Lesson]:
    return (
        db.query(Lesson)
        .filter(Lesson.module_id == module_id)
        .order_by(Lesson.order_index, Lesson.id)
        .all()
    )


def module_exam(db: Session, module_id: int) -> Quiz | None:
    return (
        db.query(Quiz)
        .filter(
            Quiz.module_id == module_id,
            Quiz.quiz_type == "phase_exam",
            Quiz.is_published.is_(True),
        )
        .order_by(Quiz.order_index, Quiz.id)
        .first()
    )


def module_project(db: Session, module_id: int) -> Project | None:
    return (
        db.query(Project)
        .filter(
            Project.module_id == module_id,
            Project.is_published.is_(True),
        )
        .order_by(Project.order_index, Project.id)
        .first()
    )


def lessons_completed(db: Session, user_id: int, module_id: int) -> tuple[int, int]:
    lessons = [lesson for lesson in module_lessons(db, module_id) if lesson.is_published]
    completed = completed_lesson_ids(db, user_id)

    return (
        len([lesson for lesson in lessons if lesson.id in completed]),
        len(lessons),
    )


def exam_passed(db: Session, user_id: int, module_id: int) -> bool:
    exam = module_exam(db, module_id)

    if exam is None:
        return False

    return (
        db.query(QuizAttempt.id)
        .filter(
            QuizAttempt.user_id == user_id,
            QuizAttempt.quiz_id == exam.id,
            QuizAttempt.passed.is_(True),
        )
        .first()
        is not None
    )


def project_submission(
    db: Session, user_id: int, module_id: int
) -> ProjectSubmission | None:
    project = module_project(db, module_id)

    if project is None:
        return None

    return (
        db.query(ProjectSubmission)
        .filter(
            ProjectSubmission.user_id == user_id,
            ProjectSubmission.project_id == project.id,
        )
        .order_by(ProjectSubmission.submitted_at.desc())
        .first()
    )


def phase_completed(db: Session, user_id: int, module: TrackModule) -> bool:
    completed, total = lessons_completed(db, user_id, module.id)

    if not total or completed < total:
        return False

    exam = module_exam(db, module.id)
    project = module_project(db, module.id)

    # A phase is complete only when its examination (if one exists) has been
    # passed.  A missing examination is treated as not passed so that unlock
    # and completion share one definition; the missing configuration is reported
    # separately by ``phase_unlock_reason``.
    exam_ok = exam is not None and exam_passed(db, user_id, module.id)
    project_ok = project is None or project_submission(db, user_id, module.id) is not None

    return exam_ok and project_ok


def phase_unlock_reason(
    db: Session, user_id: int, module: TrackModule
) -> str | None:
    """Why this phase is closed, or ``None`` when it is open."""
    modules = track_modules(db, module.track_id)

    try:
        position = next(
            index for index, item in enumerate(modules) if item.id == module.id
        )
    except StopIteration:
        return "phase_not_found"

    if position == 0:
        return None

    previous = modules[position - 1]

    previous_exam = module_exam(db, previous.id)
    if previous_exam is None:
        return "phase_exam_missing"

    if exam_passed(db, user_id, previous.id) and (
        module_project(db, previous.id) is None
        or project_submission(db, user_id, previous.id) is not None
    ):
        return None

    return "previous_phase_incomplete"


def exam_availability(
    db: Session, user_id: int, module: TrackModule
) -> dict:
    """Everything the student needs to know before opening the examination."""
    exam = module_exam(db, module.id)
    completed, total = lessons_completed(db, user_id, module.id)
    phase_reason = phase_unlock_reason(db, user_id, module)

    missing_lessons = total - completed
    reasons: list[str] = []

    if phase_reason is not None:
        reasons.append(phase_reason)

    if missing_lessons > 0:
        reasons.append("lessons_incomplete")

    return {
        "module_id": module.id,
        "module_title": module.title,
        "exam_id": exam.id if exam else None,
        "exam_title": exam.title if exam else None,
        "passing_score": exam.passing_score if exam else EXAM_PASSING_SCORE,
        "question_count": len(exam.questions) if exam else 0,
        "xp_reward": exam.xp_reward if exam else 0,
        "lessons_total": total,
        "lessons_completed": completed,
        "lessons_remaining": missing_lessons,
        "phase_unlocked": phase_reason is None,
        "phase_completed": phase_completed(db, user_id, module),
        "exam_passed": exam_passed(db, user_id, module.id),
        "available": exam is not None and not reasons,
        "reasons": reasons,
    }


def phase_status(db: Session, user_id: int, track: LearningTrack) -> list[dict]:
    """Ordered phases with their unlock and completion state."""
    payload = []

    for module in track_modules(db, track.id):
        completed, total = lessons_completed(db, user_id, module.id)
        exam = module_exam(db, module.id)
        project = module_project(db, module.id)
        submission = project_submission(db, user_id, module.id)
        reason = phase_unlock_reason(db, user_id, module)

        payload.append({
            "module_id": module.id,
            "title": module.title,
            "description": module.description,
            "order_index": module.order_index,
            "lessons_total": total,
            "lessons_completed": completed,
            "progress_percent": round(completed / total * 100) if total else 0,
            "unlocked": reason is None,
            "lock_reason": reason,
            "exam_id": exam.id if exam else None,
            "exam_passed": exam_passed(db, user_id, module.id),
            "exam_passing_score": exam.passing_score if exam else EXAM_PASSING_SCORE,
            "project_id": project.id if project else None,
            "project_submitted": submission is not None,
            "project_status": submission.status if submission else None,
            "completed": phase_completed(db, user_id, module),
        })

    return payload



MASTERY_LEVELS = ((80, "Master"), (60, "Advanced"), (40, "Practitioner"),
                  (20, "Apprentice"), (0, "Beginner"))


def _mastery_level(percent: int) -> str:
    return next(label for threshold, label in MASTERY_LEVELS
                if percent >= threshold)


def course_mastery(db: Session, user_id: int, module: TrackModule) -> dict:
    """Compute a course (module) proficiency score.

    Weights:
      - interactive activities (lesson completion): 30%
      - guided/independent practice (exercises submitted): 30%
      - final assessment (exam pass + project submission): 40%
    """
    completed, total_lessons = lessons_completed(db, user_id, module.id)
    activity_percent = round(completed / total_lessons * 100) if total_lessons else 0

    lesson_ids = [l.id for l in module_lessons(db, module.id) if l.is_published]
    exercises = (
        db.query(Exercise).filter(Exercise.lesson_id.in_(lesson_ids)).all()
        if lesson_ids else []
    )
    total_exercises = len(exercises)
    submitted_exercises = 0
    if exercises:
        submitted_exercises = len({
            r[0] for r in db.query(ExerciseSubmission.exercise_id).filter(
                ExerciseSubmission.user_id == user_id,
                ExerciseSubmission.exercise_id.in_([e.id for e in exercises]),
            ).distinct().all()
        })
    practice_percent = (
        round(submitted_exercises / total_exercises * 100) if total_exercises else 100
    )

    exam = module_exam(db, module.id)
    project = module_project(db, module.id)
    exam_ok = exam is not None and exam_passed(db, user_id, module.id)
    project_submitted = (project is not None
                        and project_submission(db, user_id, module.id) is not None)

    assessment_parts = []
    if exam is not None:
        assessment_parts.append(100 if exam_ok else 0)
    if project is not None:
        assessment_parts.append(100 if project_submitted else 0)
    assessment_percent = (
        round(sum(assessment_parts) / len(assessment_parts))
        if assessment_parts else 100
    )

    mastery_percent = round(
        0.30 * activity_percent + 0.30 * practice_percent
        + 0.40 * assessment_percent
    )

    return {
        "module_id": module.id,
        "mastery_percent": mastery_percent,
        "mastery_level": _mastery_level(mastery_percent),
        "activities_percent": activity_percent,
        "practice_percent": practice_percent,
        "assessment_percent": assessment_percent,
        "completed_lessons": completed,
        "total_lessons": total_lessons,
        "submitted_exercises": submitted_exercises,
        "total_exercises": total_exercises,
        "exam_passed": exam_ok,
        "project_submitted": project_submitted,
    }
