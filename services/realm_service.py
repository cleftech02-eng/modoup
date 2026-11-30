"""Realm map: which realms and lessons a player may access, and why.

This module is the only place those decisions are made. The frontend renders
whatever state it is handed and never derives access itself.

Unlock rules
------------
A realm is open when it is available and its prerequisite realm (if any) is
complete. A realm is complete when every required, published lesson in it has
been completed.

A lesson is
- ``completed`` when the player has completed it;
- ``locked`` when the realm is closed, the lesson is unpublished, its explicit
  prerequisite is incomplete, or an earlier required lesson in the same realm
  is still incomplete;
- ``in_progress`` when the player has an active session on it;
- ``available`` otherwise.
"""

from sqlalchemy.orm import Session

from model import Lesson, LessonCompletion, Realm


LOCKED = "locked"
AVAILABLE = "available"
IN_PROGRESS = "in_progress"
COMPLETED = "completed"


def completed_lesson_ids(db: Session, user_id: int) -> set[int]:
    rows = (
        db.query(LessonCompletion.lesson_id)
        .filter(LessonCompletion.user_id == user_id)
        .all()
    )
    return {row[0] for row in rows}


def ordered_lessons(db: Session, realm_id: int) -> list[Lesson]:
    return (
        db.query(Lesson)
        .filter(Lesson.realm_id == realm_id)
        .order_by(Lesson.order_index)
        .all()
    )


def _required_published(lessons: list[Lesson]) -> list[Lesson]:
    return [
        lesson
        for lesson in lessons
        if lesson.is_required and lesson.is_published
    ]


def realm_is_completed(lessons: list[Lesson], completed_ids: set[int]) -> bool:
    """A realm is complete once every required, published lesson is done."""
    required = _required_published(lessons)

    if not required:
        return False

    return all(lesson.id in completed_ids for lesson in required)


def realm_lock_reason(
    db: Session,
    realm: Realm,
    completed_ids: set[int],
) -> str | None:
    """Why this realm is closed, or ``None`` when it is open."""
    if not realm.is_available:
        return "realm_unavailable"

    if realm.prerequisite_realm_id is None:
        return None

    prerequisite = db.get(Realm, realm.prerequisite_realm_id)



    if prerequisite is None:
        return None

    prerequisite_lessons = ordered_lessons(db, prerequisite.id)

    if realm_is_completed(prerequisite_lessons, completed_ids):
        return None

    return "prerequisite_realm_incomplete"


def compute_node_states(
    lessons: list[Lesson],
    completed_ids: set[int],
    in_progress_ids: frozenset[int] | set[int] = frozenset(),
    realm_unlocked: bool = True,
) -> list[tuple[Lesson, str]]:
    """Decide every node state, in order.

    Pure so the rules can be tested without a database. ``lessons`` must be in
    ``order_index`` order; the ordered required-lesson rule depends on it.
    """
    states: list[tuple[Lesson, str]] = []
    required_before: set[int] = set()

    for lesson in lessons:
        if lesson.id in completed_ids:
            state = COMPLETED
        elif not realm_unlocked:
            state = LOCKED
        elif not lesson.is_published:
            state = LOCKED
        elif (
            lesson.prerequisite_lesson_id is not None
            and lesson.prerequisite_lesson_id not in completed_ids
        ):
            state = LOCKED
        elif required_before - completed_ids:
            state = LOCKED
        elif lesson.id in in_progress_ids:
            state = IN_PROGRESS
        else:
            state = AVAILABLE

        states.append((lesson, state))


        if lesson.is_required and lesson.is_published:
            required_before.add(lesson.id)

    return states


def compute_realm_progress(
    lessons: list[Lesson],
    completed_ids: set[int],
) -> dict:
    published = [lesson for lesson in lessons if lesson.is_published]
    required = [lesson for lesson in published if lesson.is_required]
    completed = [
        lesson for lesson in published if lesson.id in completed_ids
    ]
    required_completed = [
        lesson for lesson in required if lesson.id in completed_ids
    ]
    optional_completed = [
        lesson for lesson in completed if not lesson.is_required
    ]

    percent = (
        round(len(required_completed) / len(required) * 100)
        if required
        else 0
    )

    return {
        "total_lessons": len(published),
        "required_lessons": len(required),
        "optional_lessons": len(published) - len(required),
        "completed_lessons": len(completed),
        "required_completed": len(required_completed),
        "optional_completed": len(optional_completed),
        "progress_percent": percent,
        "is_completed": bool(required)
        and len(required_completed) == len(required),
    }


def get_realm_map(
    db: Session,
    user_id: int,
    realm: Realm,
    in_progress_ids: frozenset[int] | set[int] = frozenset(),
) -> dict:
    """Build the whole map for one player and one realm."""
    completed_ids = completed_lesson_ids(db, user_id)
    lessons = ordered_lessons(db, realm.id)
    reason = realm_lock_reason(db, realm, completed_ids)
    unlocked = reason is None

    nodes = [
        {
            "lesson_id": lesson.id,
            "title": lesson.title,
            "description": lesson.description,
            "order_index": lesson.order_index,
            "is_required": lesson.is_required,
            "xp_reward": lesson.xp_reward,
            "state": state,
        }
        for lesson, state in compute_node_states(
            lessons,
            completed_ids,
            in_progress_ids=in_progress_ids,
            realm_unlocked=unlocked,
        )
    ]

    prerequisite = (
        db.get(Realm, realm.prerequisite_realm_id)
        if realm.prerequisite_realm_id is not None
        else None
    )

    return {
        "realm": realm,
        "is_unlocked": unlocked,
        "lock_reason": reason,
        "prerequisite_realm": prerequisite,
        "progress": compute_realm_progress(lessons, completed_ids),
        "nodes": nodes,
    }
