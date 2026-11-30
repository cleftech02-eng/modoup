"""Seed the Frontend Development track (40 lessons, 4 examinations, 4 projects).

Idempotent and non-destructive:

* if the track already exists, nothing is written — administrator edits and
  student progress are never overwritten;
* badges are created by slug only when missing;
* the preliminary ``front-end-development`` track seeded earlier is
  unpublished, not deleted, so nothing that references it disappears.

Run with ``python -m utils.seed_frontend``.
"""

from pathlib import Path

from sqlalchemy import func

from database import SessionLocal
from model import (
    AchievementBadge,
    Exercise,
    LearningTrack,
    Lesson,
    LessonContent,
    Project,
    Quiz,
    QuizOption,
    QuizQuestion,
    Realm,
    TrackModule,
)
from utils.content import PHASES
from utils.content.videos import VIDEOS
from utils.seed_videos import renumber_lesson

TRACK_SLUG = "frontend"
TRACK_NAME = "Frontend Development"
REALM_SLUG = "frontend-development"
REALM_NAME = "Frontend Development"
PRELIMINARY_TRACK_SLUG = "front-end-development"

LESSON_XP = 20
EXAM_XP = 50
PROJECT_XP = 100
TRACK_XP = 500

MEDIA_ROOT = Path(__file__).resolve().parent.parent / "static" / "media"

BADGES = [
    {
        "slug": "first-lesson",
        "name": "First Lesson Completed",
        "description": "Finish your very first MODO-UP lesson.",
        "icon": "flag",
        "category": "lesson",
        "criteria": {"type": "lessons_completed", "count": 1, "track_slug": TRACK_SLUG},
    },
    {
        "slug": "html-explorer",
        "name": "HTML Explorer",
        "description": "Complete every lesson in the HTML Fundamentals phase.",
        "icon": "code",
        "category": "phase",
        "criteria": {"type": "module_lessons", "module_order": 1, "track_slug": TRACK_SLUG},
    },
    {
        "slug": "html-master",
        "name": "HTML Master",
        "description": "Pass the HTML examination and submit the HTML website project.",
        "icon": "award",
        "category": "phase",
        "criteria": {
            "type": "all_of",
            "track_slug": TRACK_SLUG,
            "criteria": [
                {"type": "module_exam", "module_order": 1, "track_slug": TRACK_SLUG},
                {"type": "module_project", "module_order": 1, "track_slug": TRACK_SLUG},
            ],
        },
    },
    {
        "slug": "css-designer",
        "name": "CSS Designer",
        "description": "Pass the CSS examination and submit the responsive styling project.",
        "icon": "palette",
        "category": "phase",
        "criteria": {
            "type": "all_of",
            "track_slug": TRACK_SLUG,
            "criteria": [
                {"type": "module_exam", "module_order": 2, "track_slug": TRACK_SLUG},
                {"type": "module_project", "module_order": 2, "track_slug": TRACK_SLUG},
            ],
        },
    },
    {
        "slug": "javascript-builder",
        "name": "JavaScript Builder",
        "description": "Pass the JavaScript examination and submit the interactive application.",
        "icon": "zap",
        "category": "phase",
        "criteria": {
            "type": "all_of",
            "track_slug": TRACK_SLUG,
            "criteria": [
                {"type": "module_exam", "module_order": 3, "track_slug": TRACK_SLUG},
                {"type": "module_project", "module_order": 3, "track_slug": TRACK_SLUG},
            ],
        },
    },
    {
        "slug": "react-developer",
        "name": "React Developer",
        "description": "Pass the React examination and submit the portfolio application.",
        "icon": "atom",
        "category": "phase",
        "criteria": {
            "type": "all_of",
            "track_slug": TRACK_SLUG,
            "criteria": [
                {"type": "module_exam", "module_order": 4, "track_slug": TRACK_SLUG},
                {"type": "module_project", "module_order": 4, "track_slug": TRACK_SLUG},
            ],
        },
    },
    {
        "slug": "phase-champion",
        "name": "Phase Champion",
        "description": "Pass all four phase examinations.",
        "icon": "trophy",
        "category": "track",
        "criteria": {"type": "all_exams", "track_slug": TRACK_SLUG},
    },
    {
        "slug": "frontend-graduate",
        "name": "Frontend Graduate",
        "description": (
            "Complete all 40 lessons, pass every examination and submit every "
            "practical project."
        ),
        "icon": "graduation-cap",
        "category": "track",
        "criteria": {
            "type": "all_of",
            "track_slug": TRACK_SLUG,
            "criteria": [
                {"type": "all_lessons", "track_slug": TRACK_SLUG},
                {"type": "all_exams", "track_slug": TRACK_SLUG},
                {"type": "all_projects", "track_slug": TRACK_SLUG},
            ],
        },
    },
]


def _get_or_create_realm(db) -> Realm:
    realm = (
        db.query(Realm)
        .filter((Realm.slug == REALM_SLUG) | (Realm.name == REALM_NAME))
        .first()
    )

    if realm is not None:
        return realm

    realm = Realm(
        name=REALM_NAME,
        slug=REALM_SLUG,
        description=(
            "Learn to build websites and interactive applications using HTML, "
            "CSS, JavaScript and React."
        ),
        order_index=(db.query(func.max(Realm.order_index)).scalar() or 0) + 1,
    )
    db.add(realm)
    db.flush()
    return realm


def _add_content(db, lesson: Lesson, content_type: str, order: int, **fields):
    content = LessonContent(
        lesson_id=lesson.id,
        content_type=content_type,
        order_index=order,
        is_published=True,
        **fields,
    )
    db.add(content)
    db.flush()
    return content


def _text(db, lesson, order, title, body):
    return _add_content(db, lesson, "text", order, title=title, body=body)


def _create_exercise(db, lesson: Lesson, spec: dict) -> Exercise:
    exercise = Exercise(
        lesson_id=lesson.id,
        title=spec["title"],
        instructions=spec["instructions"],
        submission_requirements=spec.get("requirements"),
        expected_output=spec.get("expected_output"),
        max_score=100,
        evaluation_criteria=spec.get("criteria"),
        xp_reward=10,
        order_index=1,
    )
    db.add(exercise)
    db.flush()
    return exercise


def _create_quiz(db, lesson: Lesson, questions: list, title: str) -> Quiz:
    quiz = Quiz(
        lesson_id=lesson.id,
        quiz_type="lesson",
        title=title,
        passing_score=70,
        xp_reward=10,
        order_index=1,
    )
    db.add(quiz)
    db.flush()

    for question_index, spec in enumerate(questions, start=1):
        question = QuizQuestion(
            quiz_id=quiz.id,
            prompt=spec["prompt"],
            question_type="single",
            explanation=spec.get("explanation"),
            order_index=question_index,
            points=1,
        )
        db.add(question)
        db.flush()

        for option_index, (text, is_correct) in enumerate(
            spec["options"], start=1
        ):
            db.add(QuizOption(
                question_id=question.id,
                text=text,
                is_correct=is_correct,
                order_index=option_index,
            ))

    return quiz


def _build_lesson(
    db,
    module: TrackModule,
    spec: dict,
    order: int,
    video: dict | None = None,
) -> Lesson:
    lesson = Lesson(
        title=spec["title"],
        description=spec["description"],
        content=spec["explanation"],
        order_index=order,
        realm_id=module.track.realm_id,
        module_id=module.id,
        estimated_minutes=spec["minutes"],
        xp_reward=LESSON_XP,
    )
    db.add(lesson)
    db.flush()

    _text(db, lesson, 1, "Introduction", spec["intro"])

    _text(
        db,
        lesson,
        2,
        "Learning objectives",
        "\n".join(f"- {item}" for item in spec["objectives"]),
    )

    _text(db, lesson, 3, "Why this matters", spec["why"])

    _text(db, lesson, 4, "Concept explained", spec["explanation"])

    _text(db, lesson, 5, "Everyday examples", spec["analogy"])

    _text(
        db,
        lesson,
        6,
        "Key terminology",
        "\n".join(f"**{term}** — {meaning}" for term, meaning in spec["terminology"]),
    )

    video = video or {}
    shift = 1 if video else 0

    if video:
        _add_content(
            db,
            lesson,
            "video",
            7,
            title=video["title"],
            description=video["note"],
            body=f"{video['channel']} · published {video['published']}",
            video_url=video["embed_url"],
            duration_seconds=video["duration_seconds"],
            extra_data={
                "watch_url": video["url"],
                "channel": video["channel"],
                "published": video["published"],
            },
        )

    image = spec.get("image")

    if image and (MEDIA_ROOT / image["file"]).exists():
        _add_content(
            db,
            lesson,
            "image",
            7 + shift,
            title=image.get("caption"),
            media_url=f"/media/{image['file']}",
            alt_text=image["alt"],
            description=image.get("caption"),
        )

    code = spec["code"]

    _add_content(
        db,
        lesson,
        "code",
        8 + shift,
        title=code["title"],
        language=code["language"],
        code=code["code"],
        expected_output=code.get("output"),
        body=code.get("explanation"),
    )

    _text(
        db,
        lesson,
        9 + shift,
        "Step-by-step walkthrough",
        "\n".join(
            f"{index}. {step}"
            for index, step in enumerate(spec["walkthrough"], start=1)
        ),
    )

    _text(db, lesson, 10 + shift, "Try it yourself", spec["activity"])

    exercise = _create_exercise(db, lesson, spec["exercise"])
    _add_content(
        db,
        lesson,
        "exercise",
        11 + shift,
        title=exercise.title,
        description=exercise.instructions,
        exercise_id=exercise.id,
    )

    quiz = _create_quiz(
        db, lesson, spec["quiz"], f"Knowledge check: {spec['title']}"
    )
    _add_content(
        db,
        lesson,
        "quiz",
        12 + shift,
        title=quiz.title,
        quiz_id=quiz.id,
    )

    _text(
        db,
        lesson,
        13 + shift,
        "Recap and key takeaways",
        spec["recap"]
        + "\n\n"
        + "\n".join(f"- {item}" for item in spec["takeaways"]),
    )


    renumber_lesson(db, lesson)

    return lesson


def _create_exam(db, module: TrackModule, questions: list) -> Quiz:
    exam = Quiz(
        module_id=module.id,
        lesson_id=None,
        quiz_type="phase_exam",
        title=f"{module.title} Examination",
        description=(
            "Twenty questions covering the whole phase. You need 70% to pass and "
            "you can retake it as often as you need."
        ),
        passing_score=70,
        xp_reward=EXAM_XP,
        order_index=1,
    )
    db.add(exam)
    db.flush()

    for question_index, spec in enumerate(questions, start=1):
        question = QuizQuestion(
            quiz_id=exam.id,
            prompt=spec["prompt"],
            question_type="single",
            explanation=spec.get("explanation"),
            order_index=question_index,
            points=1,
        )
        db.add(question)
        db.flush()

        for option_index, (text, is_correct) in enumerate(
            spec["options"], start=1
        ):
            db.add(QuizOption(
                question_id=question.id,
                text=text,
                is_correct=is_correct,
                order_index=option_index,
            ))

    return exam


def _create_project(
    db,
    track: LearningTrack,
    module: TrackModule,
    spec: dict,
    is_final: bool,
) -> Project:
    project = Project(
        track_id=track.id,
        module_id=module.id,
        title=spec["title"],
        description=spec["description"],
        instructions=spec["instructions"],
        objectives=spec["objectives"],
        requirements=spec["requirements"],
        recommended_technologies=spec["technologies"],
        evaluation_criteria=spec["criteria"],
        submission_format=spec["format"],
        is_final=is_final,
        xp_reward=PROJECT_XP,
        order_index=module.order_index,
    )
    db.add(project)
    db.flush()
    return project


def _ensure_badges(db, verbose: bool) -> int:
    created = 0
    existing = {
        row[0] for row in db.query(AchievementBadge.slug).all()
    }

    for index, spec in enumerate(BADGES, start=1):
        if spec["slug"] in existing:
            continue

        db.add(AchievementBadge(
            slug=spec["slug"],
            name=spec["name"],
            description=spec["description"],
            icon=spec["icon"],
            category=spec["category"],
            criteria=spec["criteria"],
            xp_reward=0,
            order_index=index,
        ))
        created += 1

    if verbose and created:
        print(f"Created {created} achievement badges.")

    return created


def seed_frontend(verbose: bool = True) -> bool:
    """Seed the track once. Returns False when it already exists."""
    db = SessionLocal()

    try:
        track = (
            db.query(LearningTrack)
            .filter(LearningTrack.slug == TRACK_SLUG)
            .first()
        )

        _ensure_badges(db, verbose)

        if track is not None:
            db.commit()

            if verbose:
                print(
                    "Frontend Development track already exists; "
                    "content left untouched."
                )
            return False


        preliminary = (
            db.query(LearningTrack)
            .filter(LearningTrack.slug == PRELIMINARY_TRACK_SLUG)
            .first()
        )

        if preliminary is not None and preliminary.is_published:
            preliminary.is_published = False

        realm = _get_or_create_realm(db)

        track = LearningTrack(
            name=TRACK_NAME,
            slug=TRACK_SLUG,
            description=(
                "Learn to build websites and interactive applications using "
                "HTML, CSS, JavaScript and React."
            ),
            order_index=(
                db.query(func.max(LearningTrack.order_index)).scalar() or 0
            )
            + 1,
            xp_reward=TRACK_XP,
            realm_id=realm.id,
        )
        db.add(track)
        db.flush()

        next_order = (
            db.query(func.max(Lesson.order_index))
            .filter(Lesson.realm_id == realm.id)
            .scalar()
            or 0
        )

        lessons_created = 0

        for module_index, module_spec in enumerate(PHASES, start=1):
            module = TrackModule(
                track_id=track.id,
                title=module_spec["title"],
                description=module_spec["description"],
                order_index=module_index,
                xp_reward=EXAM_XP,
            )
            db.add(module)
            db.flush()

            for lesson_index, lesson_spec in enumerate(
                module_spec["lessons"], start=1
            ):
                next_order += 1
                _build_lesson(
                    db,
                    module,
                    lesson_spec,
                    next_order,
                    VIDEOS.get((module_index, lesson_index)),
                )
                lessons_created += 1

            _create_exam(db, module, module_spec["exam"])
            _create_project(
                db,
                track,
                module,
                module_spec["project"],
                is_final=module_index == len(PHASES),
            )

        db.commit()

        if verbose:
            print(
                "Seeded Frontend Development: "
                f"1 track, {len(PHASES)} phases, {lessons_created} lessons, "
                f"{len(PHASES)} examinations, {len(PHASES)} projects."
            )

        return True
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_frontend()
