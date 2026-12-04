"""Technology skills for the learning profile.

The MVP teaches through one Frontend track, but a learner's profile tracks
four technologies: HTML, CSS, JavaScript and Python. A skill is derived from
the lessons a student has completed, then stored on ``user_skills`` so later
features - the planned chat tutor in particular - can read it directly.

Nothing here awards XP or changes lesson state; it only summarises progress.
"""

from sqlalchemy.orm import Session, joinedload

from model import Lesson
from model.learning import TrackModule
from model.skill import TECHNOLOGIES, UserSkill
from services.realm_service import completed_lesson_ids

# Lessons that count towards one skill level. Ten HTML lessons (one phase) are
# therefore worth two levels, which keeps the scale readable at MVP size.
LEVEL_LESSONS = 4
MAX_LEVEL = 5

# A lesson belongs to a technology through its module or track name; the title
# is the fallback for lessons placed straight in a realm.
TECHNOLOGY_KEYWORDS = {
    "HTML": ("html", "markup", "semantic web"),
    "CSS": ("css", "styling", "stylesheet"),
    "JavaScript": ("javascript", "ecmascript", "react", "js"),
    "Python": ("python", "django", "flask"),
}


def skill_level(completed_lessons: int) -> int:
    """Skill level implied by completed lessons, from 1 to :data:`MAX_LEVEL`."""
    level = 1 + max(completed_lessons, 0) // LEVEL_LESSONS

    return min(level, MAX_LEVEL)


def technology_for_lesson(lesson: Lesson) -> str | None:
    """The technology a lesson teaches, decided by the backend's own labels."""
    parts = [lesson.title or ""]

    if lesson.module is not None:
        parts.append(lesson.module.title or "")

        if lesson.module.track is not None:
            parts.append(lesson.module.track.name or "")

    haystack = " ".join(parts).lower()
    best: tuple[int, str] | None = None

    for technology, keywords in TECHNOLOGY_KEYWORDS.items():
        for keyword in keywords:
            # The longest matching keyword wins, so "javascript" beats "js".
            if keyword in haystack and (best is None or len(keyword) > best[0]):
                best = (len(keyword), technology)

    return best[1] if best else None


def _published_lessons(db: Session) -> list[Lesson]:
    return (
        db.query(Lesson)
        .options(joinedload(Lesson.module).joinedload(TrackModule.track))
        .filter(Lesson.is_published.is_(True))
        .all()
    )


def compute_skills(db: Session, user_id: int) -> list[dict]:
    """Every technology with its totals for one student, in display order."""
    completed_ids = completed_lesson_ids(db, user_id)
    totals = {
        technology: {"completed": 0, "total": 0} for technology in TECHNOLOGIES
    }

    for lesson in _published_lessons(db):
        technology = technology_for_lesson(lesson)

        if technology is None:
            continue

        totals[technology]["total"] += 1

        if lesson.id in completed_ids:
            totals[technology]["completed"] += 1

    return [
        {
            "technology": technology,
            "completed_lessons": counts["completed"],
            "total_lessons": counts["total"],
            "progress_percent": (
                round(counts["completed"] / counts["total"] * 100)
                if counts["total"]
                else 0
            ),
            "level": skill_level(counts["completed"]),
        }
        for technology, counts in totals.items()
    ]


def refresh_skills(db: Session, user_id: int) -> list[UserSkill]:
    """Recompute and upsert the stored skill rows. The caller commits."""
    existing = {
        row.technology: row
        for row in db.query(UserSkill).filter(UserSkill.user_id == user_id).all()
    }

    rows: list[UserSkill] = []

    for item in compute_skills(db, user_id):
        row = existing.get(item["technology"])

        if row is None:
            row = UserSkill(user_id=user_id, technology=item["technology"])
            db.add(row)

        row.completed_lessons = item["completed_lessons"]
        row.total_lessons = item["total_lessons"]
        row.progress_percent = item["progress_percent"]
        row.level = item["level"]
        rows.append(row)

    return rows
