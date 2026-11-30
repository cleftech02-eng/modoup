"""Achievement badge evaluation.

Badges are rows with a JSON criterion, so an administrator can add a new badge
without a code change. Evaluation reads real records only — it never trusts
anything the client sends — and ``user_badges``' unique pair makes awarding
idempotent.
"""

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from model import (
    AchievementBadge,
    Lesson,
    LearningTrack,
    Project,
    ProjectSubmission,
    Quiz,
    QuizAttempt,
    TrackModule,
    User,
    UserBadge,
)
from services.realm_service import completed_lesson_ids

DEFAULT_TRACK_SLUG = "frontend"


def badge_catalogue(db: Session) -> list[AchievementBadge]:
    return (
        db.query(AchievementBadge)
        .filter(AchievementBadge.is_active.is_(True))
        .order_by(AchievementBadge.order_index, AchievementBadge.id)
        .all()
    )


def user_badges(db: Session, user_id: int) -> list[UserBadge]:
    return (
        db.query(UserBadge)
        .filter(UserBadge.user_id == user_id)
        .order_by(UserBadge.earned_at, UserBadge.id)
        .all()
    )


def _track(db: Session, criteria: dict) -> LearningTrack | None:
    slug = criteria.get("track_slug", DEFAULT_TRACK_SLUG)

    return (
        db.query(LearningTrack)
        .filter(LearningTrack.slug == slug)
        .first()
    )


def _module(db: Session, track: LearningTrack, order: int) -> TrackModule | None:
    return (
        db.query(TrackModule)
        .filter(
            TrackModule.track_id == track.id,
            TrackModule.order_index == order,
        )
        .first()
    )


def _module_lessons(db: Session, module_id: int) -> list[Lesson]:
    return (
        db.query(Lesson)
        .filter(Lesson.module_id == module_id, Lesson.is_published.is_(True))
        .all()
    )


def _module_exam_passed(db: Session, user_id: int, module_id: int) -> bool:
    exam_ids = [
        row[0]
        for row in db.query(Quiz.id).filter(
            Quiz.module_id == module_id, Quiz.quiz_type == "phase_exam"
        )
    ]

    if not exam_ids:
        return False

    return (
        db.query(QuizAttempt.id)
        .filter(
            QuizAttempt.user_id == user_id,
            QuizAttempt.quiz_id.in_(exam_ids),
            QuizAttempt.passed.is_(True),
        )
        .first()
        is not None
    )


def _module_project_submitted(db: Session, user_id: int, module_id: int) -> bool:
    project_ids = [
        row[0]
        for row in db.query(Project.id).filter(Project.module_id == module_id)
    ]

    if not project_ids:
        return False

    return (
        db.query(ProjectSubmission.id)
        .filter(
            ProjectSubmission.user_id == user_id,
            ProjectSubmission.project_id.in_(project_ids),
        )
        .first()
        is not None
    )


def _track_modules(db: Session, track_id: int) -> list[TrackModule]:
    return (
        db.query(TrackModule)
        .filter(TrackModule.track_id == track_id)
        .order_by(TrackModule.order_index)
        .all()
    )


def criteria_met(db: Session, user: User, criteria: dict) -> bool:
    """Evaluate one criterion tree against the student's real records."""
    kind = criteria.get("type")

    if kind == "all_of":
        return all(
            criteria_met(db, user, child) for child in criteria.get("criteria", [])
        )

    if kind == "any_of":
        return any(
            criteria_met(db, user, child) for child in criteria.get("criteria", [])
        )

    track = _track(db, criteria)

    if track is None:
        return False

    modules = _track_modules(db, track.id)

    if kind == "lessons_completed":
        completed = completed_lesson_ids(db, user.id)
        return len(completed) >= int(criteria.get("count", 1))

    if kind == "module_lessons":
        module = _module(db, track, int(criteria.get("module_order", 1)))

        if module is None:
            return False

        lessons = _module_lessons(db, module.id)
        completed = completed_lesson_ids(db, user.id)

        return bool(lessons) and all(
            lesson.id in completed for lesson in lessons
        )

    if kind == "module_exam":
        module = _module(db, track, int(criteria.get("module_order", 1)))
        return module is not None and _module_exam_passed(db, user.id, module.id)

    if kind == "module_project":
        module = _module(db, track, int(criteria.get("module_order", 1)))
        return module is not None and _module_project_submitted(
            db, user.id, module.id
        )

    if kind == "all_exams":
        return bool(modules) and all(
            _module_exam_passed(db, user.id, module.id) for module in modules
        )

    if kind == "all_projects":
        return bool(modules) and all(
            _module_project_submitted(db, user.id, module.id)
            for module in modules
        )

    if kind == "all_lessons":
        lessons = [
            lesson
            for module in modules
            for lesson in _module_lessons(db, module.id)
        ]
        completed = completed_lesson_ids(db, user.id)

        return bool(lessons) and all(lesson.id in completed for lesson in lessons)

    return False


def evaluate_and_award(db: Session, user: User) -> list[UserBadge]:
    """Award every badge whose criterion is satisfied, exactly once.

    Returns only the awards created by this call, so callers can tell the
    student what is new.
    """
    earned_ids = {
        row[0]
        for row in db.query(UserBadge.badge_id).filter(
            UserBadge.user_id == user.id
        )
    }
    awarded: list[UserBadge] = []

    for badge in badge_catalogue(db):
        if badge.id in earned_ids:
            continue

        if not criteria_met(db, user, badge.criteria or {}):
            continue

        award = UserBadge(
            user_id=user.id,
            badge_id=badge.id,
            earned_at=datetime.now(timezone.utc),
        )

        try:
            with db.begin_nested():
                db.add(award)
        except IntegrityError:

            continue

        awarded.append(award)

    if awarded:
        db.flush()

    return awarded


def serialize_user_badge(award: UserBadge) -> dict:
    return {
        "id": award.id,
        "slug": award.badge.slug,
        "name": award.badge.name,
        "description": award.badge.description,
        "icon": award.badge.icon,
        "category": award.badge.category,
        "earned_at": award.earned_at,
    }
