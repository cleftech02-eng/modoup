"""Learning tracks: catalogue, module detail and per-student progress.

Lesson states and completion are read from the existing progression tables, so
a track never has its own parallel notion of what is unlocked or finished.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import (
    Lesson,
    LessonCompletion,
    LearningTrack,
    Project,
    ProjectSubmission,
    Realm,
    TrackModule,
)
from services.realm_service import (
    completed_lesson_ids,
    compute_node_states,
    ordered_lessons,
    realm_lock_reason,
)


def list_tracks(db: Session) -> list[LearningTrack]:
    return (
        db.query(LearningTrack)
        .filter(LearningTrack.is_published.is_(True))
        .order_by(LearningTrack.order_index, LearningTrack.id)
        .all()
    )


def get_track(db: Session, track_id: int) -> LearningTrack:
    track = db.get(LearningTrack, track_id)

    if track is None or not track.is_published:
        raise HTTPException(status_code=404, detail="Learning track not found")

    return track


def _states_for_realms(
    db: Session,
    user_id: int,
    realm_ids: set[int],
) -> dict[int, str]:
    """Lesson states for every realm a track's lessons live in."""
    completed = completed_lesson_ids(db, user_id)
    states: dict[int, str] = {}

    for realm_id in realm_ids:
        realm = db.get(Realm, realm_id)

        if realm is None:
            continue

        unlocked = realm_lock_reason(db, realm, completed) is None

        for lesson, state in compute_node_states(
            ordered_lessons(db, realm_id),
            completed,
            realm_unlocked=unlocked,
        ):
            states[lesson.id] = state

    return states


def _module_lessons(db: Session, module: TrackModule) -> list[Lesson]:
    return (
        db.query(Lesson)
        .filter(Lesson.module_id == module.id)
        .order_by(Lesson.order_index, Lesson.id)
        .all()
    )


def _module_projects(db: Session, module: TrackModule) -> list[Project]:
    return (
        db.query(Project)
        .filter(Project.module_id == module.id, Project.is_published.is_(True))
        .order_by(Project.order_index, Project.id)
        .all()
    )


def _submitted_project_map(
    db: Session,
    user_id: int,
    project_ids: list[int],
) -> dict[int, ProjectSubmission]:
    if not project_ids:
        return {}

    rows = (
        db.query(ProjectSubmission)
        .filter(
            ProjectSubmission.user_id == user_id,
            ProjectSubmission.project_id.in_(project_ids),
        )
        .order_by(ProjectSubmission.submitted_at.desc(), ProjectSubmission.id.desc())
        .all()
    )

    latest: dict[int, ProjectSubmission] = {}

    for row in rows:
        latest.setdefault(row.project_id, row)

    return latest


def _project_summary(project: Project, submission: ProjectSubmission | None) -> dict:
    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "is_final": project.is_final,
        "xp_reward": project.xp_reward,
        "submitted": submission is not None,
        "submission_status": submission.status if submission else None,
        "score": submission.score if submission else None,
    }


def _percent(completed: int, total: int) -> int:
    return round(completed / total * 100) if total else 0


def track_detail(db: Session, user_id: int, track: LearningTrack) -> dict:
    modules = sorted(track.modules, key=lambda m: (m.order_index, m.id))
    lessons_by_module: dict[int, list[Lesson]] = {
        module.id: _module_lessons(db, module) for module in modules
    }

    realm_ids = {
        lesson.realm_id
        for lessons in lessons_by_module.values()
        for lesson in lessons
    }
    states = _states_for_realms(db, user_id, realm_ids)
    completed = completed_lesson_ids(db, user_id)

    module_payloads = []
    total_lessons = 0
    completed_lessons = 0

    all_projects = sorted(track.projects, key=lambda p: (p.order_index, p.id))
    module_projects_map = {
        module.id: _module_projects(db, module) for module in modules
    }


    project_ids = [project.id for project in all_projects]

    for module_projects in module_projects_map.values():
        project_ids.extend(project.id for project in module_projects)

    submissions = _submitted_project_map(db, user_id, project_ids)

    for module in modules:
        lessons = lessons_by_module[module.id]
        module_completed = sum(1 for lesson in lessons if lesson.id in completed)

        total_lessons += len(lessons)
        completed_lessons += module_completed

        module_projects = module_projects_map[module.id]

        module_payloads.append({
            "id": module.id,
            "title": module.title,
            "description": module.description,
            "order_index": module.order_index,
            "xp_reward": module.xp_reward,
            "total_lessons": len(lessons),
            "completed_lessons": module_completed,
            "progress_percent": _percent(module_completed, len(lessons)),
            "is_completed": bool(lessons) and module_completed == len(lessons),
            "lessons": [
                {
                    "id": lesson.id,
                    "title": lesson.title,
                    "description": lesson.description,
                    "order_index": lesson.order_index,
                    "xp_reward": lesson.xp_reward,
                    "estimated_minutes": lesson.estimated_minutes,
                    "state": states.get(lesson.id, "locked"),
                    "locked": states.get(lesson.id, "locked") == "locked",
                    "completed": lesson.id in completed,
                }
                for lesson in lessons
            ],
            "projects": [
                _project_summary(project, submissions.get(project.id))
                for project in module_projects
            ],
        })

    return {
        "id": track.id,
        "name": track.name,
        "slug": track.slug,
        "description": track.description,
        "image_url": track.image_url,
        "order_index": track.order_index,
        "xp_reward": track.xp_reward,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "progress_percent": _percent(completed_lessons, total_lessons),
        "is_completed": bool(total_lessons) and completed_lessons == total_lessons,
        "modules": module_payloads,
        "projects": [
            _project_summary(project, submissions.get(project.id))
            for project in all_projects
        ],
    }


def track_progress(db: Session, user_id: int, track: LearningTrack) -> dict:
    modules = sorted(track.modules, key=lambda m: (m.order_index, m.id))

    completed = completed_lesson_ids(db, user_id)
    module_payloads = []
    total_lessons = 0
    completed_lessons = 0

    for module in modules:
        lessons = _module_lessons(db, module)
        module_completed = sum(1 for lesson in lessons if lesson.id in completed)

        total_lessons += len(lessons)
        completed_lessons += module_completed

        module_payloads.append({
            "module_id": module.id,
            "title": module.title,
            "total_lessons": len(lessons),
            "completed_lessons": module_completed,
            "progress_percent": _percent(module_completed, len(lessons)),
            "is_completed": bool(lessons) and module_completed == len(lessons),
        })

    projects = (
        db.query(Project)
        .filter(Project.track_id == track.id, Project.is_published.is_(True))
        .all()
    )
    submitted = _submitted_project_map(
        db, user_id, [project.id for project in projects]
    )

    return {
        "track_id": track.id,
        "name": track.name,
        "slug": track.slug,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "progress_percent": _percent(completed_lessons, total_lessons),
        "is_completed": bool(total_lessons) and completed_lessons == total_lessons,
        "total_projects": len(projects),
        "completed_projects": len(submitted),
        "modules": module_payloads,
    }


def track_summary(db: Session, user_id: int, track: LearningTrack) -> dict:
    modules = sorted(track.modules, key=lambda m: (m.order_index, m.id))
    lesson_ids: list[int] = []

    for module in modules:
        lesson_ids.extend(lesson.id for lesson in _module_lessons(db, module))

    completed = completed_lesson_ids(db, user_id)
    completed_lessons = len([lesson_id for lesson_id in lesson_ids if lesson_id in completed])

    return {
        "id": track.id,
        "name": track.name,
        "slug": track.slug,
        "description": track.description,
        "image_url": track.image_url,
        "order_index": track.order_index,
        "xp_reward": track.xp_reward,
        "module_count": len(modules),
        "lesson_count": len(lesson_ids),
        "completed_lessons": completed_lessons,
        "progress_percent": _percent(completed_lessons, len(lesson_ids)),
    }
