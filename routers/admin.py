from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from auth.dependencies import require_admin
from database import get_db
from model import (
    AchievementBadge,
    AuditLog,
    Realm,
    User,
    Exercise,
    LearningTrack,
    Lesson,
    LessonCompletion,
    LessonContent,
    Project,
    ProjectSubmission,
    Quiz,
    QuizAttempt,
    QuizOption,
    QuizQuestion,
    TrackModule,
    User,
    UserBadge,
    XpTransaction,
)
from schemes.admin import (
    AnnouncementIn,
    BadgeIn,
    BadgePatch,
    ContentIn,
    ContentPatch,
    OptionPatch,
    QuestionPatch,
    ExerciseIn,
    ExercisePatch,
    LessonIn,
    LessonPatch,
    ModuleIn,
    ModulePatch,
    OptionIn,
    ProjectIn,
    ProjectPatch,
    ProjectReviewIn,
    QuestionIn,
    QuizIn,
    QuizPatch,
    TrackIn,
    TrackPatch,
    UserPatch,
    XpAdjustmentIn,
    RealmIn,
    RealmPatch,
    AuditLogOut,
)
from services import badge_service
from services import security_service

router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
    dependencies=[Depends(require_admin)],
)

def _get(db: Session, model, object_id: int, label: str):
    obj = db.get(model, object_id)

    if obj is None:
        raise HTTPException(status_code=404, detail=f"{label} not found")

    return obj


def _apply(obj, payload, *, exclude: set[str] | None = None) -> None:
    for field, value in payload.model_dump(
        exclude_unset=True, exclude=exclude or set()
    ).items():
        setattr(obj, field, value)


def _commit(db: Session, conflict: str) -> None:
    """Commit, turning a unique-constraint clash into a clear 409."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=conflict)


def _track(obj: LearningTrack) -> dict:
    return {
        "id": obj.id,
        "name": obj.name,
        "slug": obj.slug,
        "description": obj.description,
        "image_url": obj.image_url,
        "order_index": obj.order_index,
        "xp_reward": obj.xp_reward,
        "realm_id": obj.realm_id,
        "is_published": obj.is_published,
    }


def _module(obj: TrackModule) -> dict:
    return {
        "id": obj.id,
        "track_id": obj.track_id,
        "title": obj.title,
        "description": obj.description,
        "order_index": obj.order_index,
        "xp_reward": obj.xp_reward,
        "lesson_count": len(obj.lessons),
    }


def _lesson(obj: Lesson) -> dict:
    return {
        "id": obj.id,
        "title": obj.title,
        "description": obj.description,
        "technology": obj.technology,
        "difficulty": obj.difficulty,
        "content": obj.content,
        "order_index": obj.order_index,
        "realm_id": obj.realm_id,
        "module_id": obj.module_id,
        "xp_reward": obj.xp_reward,
        "estimated_minutes": obj.estimated_minutes,
        "is_required": obj.is_required,
        "is_published": obj.is_published,
        "require_quiz_pass": obj.require_quiz_pass,
        "require_exercise_submission": obj.require_exercise_submission,
        "content_blocks": len(obj.contents),
    }


def _content(obj: LessonContent) -> dict:
    return {
        "id": obj.id,
        "lesson_id": obj.lesson_id,
        "content_type": obj.content_type,
        "title": obj.title,
        "description": obj.description,
        "order_index": obj.order_index,
        "is_published": obj.is_published,
        "body": obj.body,
        "media_url": obj.media_url,
        "alt_text": obj.alt_text,
        "video_url": obj.video_url,
        "captions_url": obj.captions_url,
        "language": obj.language,
        "code": obj.code,
        "expected_output": obj.expected_output,
        "duration_seconds": obj.duration_seconds,
        "extra_data": obj.extra_data,
        "quiz_id": obj.quiz_id,
        "exercise_id": obj.exercise_id,
        "project_id": obj.project_id,
    }


def _quiz(obj: Quiz) -> dict:
    return {
        "id": obj.id,
        "lesson_id": obj.lesson_id,
        "module_id": obj.module_id,
        "quiz_type": obj.quiz_type,
        "title": obj.title,
        "description": obj.description,
        "passing_score": obj.passing_score,
        "xp_reward": obj.xp_reward,
        "order_index": obj.order_index,
        "is_published": obj.is_published,
        "question_count": len(obj.questions),
    }


def _question(obj: QuizQuestion) -> dict:
    return {
        "id": obj.id,
        "quiz_id": obj.quiz_id,
        "prompt": obj.prompt,
        "question_type": obj.question_type,
        "explanation": obj.explanation,
        "order_index": obj.order_index,
        "points": obj.points,
        "options": [
            {
                "id": option.id,
                "text": option.text,
                "is_correct": option.is_correct,
                "order_index": option.order_index,
            }
            for option in sorted(obj.options, key=lambda o: o.order_index)
        ],
    }


def _exercise(obj: Exercise) -> dict:
    return {
        "id": obj.id,
        "lesson_id": obj.lesson_id,
        "title": obj.title,
        "description": obj.description,
        "instructions": obj.instructions,
        "language": obj.language,
        "starter_code": obj.starter_code,
        "expected_output": obj.expected_output,
        "submission_requirements": obj.submission_requirements,
        "max_score": obj.max_score,
        "evaluation_criteria": obj.evaluation_criteria,
        "xp_reward": obj.xp_reward,
        "order_index": obj.order_index,
        "is_published": obj.is_published,
    }


def _project(obj: Project) -> dict:
    return {
        "id": obj.id,
        "track_id": obj.track_id,
        "module_id": obj.module_id,
        "lesson_id": obj.lesson_id,
        "title": obj.title,
        "description": obj.description,
        "instructions": obj.instructions,
        "objectives": obj.objectives,
        "requirements": obj.requirements,
        "recommended_technologies": obj.recommended_technologies,
        "evaluation_criteria": obj.evaluation_criteria,
        "submission_format": obj.submission_format,
        "is_final": obj.is_final,
        "xp_reward": obj.xp_reward,
        "order_index": obj.order_index,
        "is_published": obj.is_published,
    }


def _badge(obj: AchievementBadge) -> dict:
    return {
        "id": obj.id,
        "slug": obj.slug,
        "name": obj.name,
        "description": obj.description,
        "icon": obj.icon,
        "category": obj.category,
        "criteria": obj.criteria,
        "xp_reward": obj.xp_reward,
        "order_index": obj.order_index,
        "is_active": obj.is_active,
    }





@router.get("/tracks")
def list_tracks(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(LearningTrack).order_by(LearningTrack.order_index, LearningTrack.id)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_track(track) for track in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/tracks", status_code=201)
def create_track(data: TrackIn, db: Session = Depends(get_db)):
    if db.query(LearningTrack).filter(LearningTrack.slug == data.slug).first():
        raise HTTPException(status_code=409, detail="Slug already exists")

    track = LearningTrack(**data.model_dump())
    db.add(track)
    _commit(db, "A track with that slug or order already exists")
    db.refresh(track)
    return _track(track)


@router.get("/tracks/{track_id}")
def get_track(track_id: int, db: Session = Depends(get_db)):
    return _track(_get(db, LearningTrack, track_id, "Track"))


@router.patch("/tracks/{track_id}")
def update_track(
    track_id: int, data: TrackPatch, db: Session = Depends(get_db)
):
    track = _get(db, LearningTrack, track_id, "Track")
    _apply(track, data)
    db.commit()
    return _track(track)


@router.delete("/tracks/{track_id}", status_code=204)
def delete_track(track_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, LearningTrack, track_id, "Track"))
    db.commit()

@router.get("/tracks/{track_id}/modules")
def list_modules(
    track_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _get(db, LearningTrack, track_id, "Track")
    query = (
        db.query(TrackModule)
        .filter(TrackModule.track_id == track_id)
        .order_by(TrackModule.order_index, TrackModule.id)
    )
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_module(module) for module in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/tracks/{track_id}/modules", status_code=201)
def create_module(
    track_id: int, data: ModuleIn, db: Session = Depends(get_db)
):
    _get(db, LearningTrack, track_id, "Track")
    module = TrackModule(track_id=track_id, **data.model_dump())
    db.add(module)
    _commit(db, "A module with that order already exists in this track")
    db.refresh(module)
    return _module(module)

@router.patch("/modules/{module_id}")
def update_module(
    module_id: int, data: ModulePatch, db: Session = Depends(get_db)
):
    module = _get(db, TrackModule, module_id, "Module")
    _apply(module, data)
    db.commit()
    return _module(module)

@router.delete("/modules/{module_id}", status_code=204)
def delete_module(module_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, TrackModule, module_id, "Module"))
    db.commit()

@router.get("/modules/{module_id}/lessons")
def list_lessons(
    module_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _get(db, TrackModule, module_id, "Module")
    query = (
        db.query(Lesson)
        .filter(Lesson.module_id == module_id)
        .order_by(Lesson.order_index, Lesson.id)
    )
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_lesson(lesson) for lesson in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/modules/{module_id}/lessons", status_code=201)
def create_lesson(
    module_id: int, data: LessonIn, db: Session = Depends(get_db)
):
    module = _get(db, TrackModule, module_id, "Module")

    if module.track.realm_id is None:
        raise HTTPException(
            status_code=400,
            detail="This track has no realm, so lessons cannot be placed in it",
        )

    lesson = Lesson(
        realm_id=module.track.realm_id,
        module_id=module.id,
        **data.model_dump(),
    )
    db.add(lesson)
    _commit(db, "A lesson with that order already exists in this realm")
    db.refresh(lesson)
    return _lesson(lesson)


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = _get(db, Lesson, lesson_id, "Lesson")
    payload = _lesson(lesson)
    payload["contents"] = [_content(item) for item in lesson.contents]
    payload["quizzes"] = [_quiz(quiz) for quiz in lesson.quizzes]
    return payload


@router.patch("/lessons/{lesson_id}")
def update_lesson(
    lesson_id: int, data: LessonPatch, db: Session = Depends(get_db)
):
    lesson = _get(db, Lesson, lesson_id, "Lesson")
    _apply(lesson, data)
    db.commit()
    return _lesson(lesson)


@router.delete("/lessons/{lesson_id}", status_code=204)
def delete_lesson(lesson_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, Lesson, lesson_id, "Lesson"))
    db.commit()





@router.get("/lessons/{lesson_id}/contents")
def list_contents(
    lesson_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _get(db, Lesson, lesson_id, "Lesson")
    query = (
        db.query(LessonContent)
        .filter(LessonContent.lesson_id == lesson_id)
        .order_by(LessonContent.order_index, LessonContent.id)
    )
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_content(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/lessons/{lesson_id}/contents", status_code=201)
def create_content(
    lesson_id: int, data: ContentIn, db: Session = Depends(get_db)
):
    lesson = _get(db, Lesson, lesson_id, "Lesson")
    content = LessonContent(lesson_id=lesson.id, **data.model_dump())
    db.add(content)
    _commit(db, "A content block with that order already exists in this lesson")
    db.refresh(content)
    return _content(content)


@router.patch("/contents/{content_id}")
def update_content(
    content_id: int, data: ContentPatch, db: Session = Depends(get_db)
):
    content = _get(db, LessonContent, content_id, "Content block")
    _apply(content, data)
    db.commit()
    return _content(content)


@router.delete("/contents/{content_id}", status_code=204)
def delete_content(content_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, LessonContent, content_id, "Content block"))
    db.commit()





@router.post("/lessons/{lesson_id}/quizzes", status_code=201)
def create_lesson_quiz(
    lesson_id: int, data: QuizIn, db: Session = Depends(get_db)
):
    lesson = _get(db, Lesson, lesson_id, "Lesson")
    quiz = Quiz(lesson_id=lesson.id, quiz_type="lesson", **data.model_dump(
        exclude={"lesson_id", "module_id", "quiz_type"}
    ))
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return _quiz(quiz)


@router.post("/modules/{module_id}/exam", status_code=201)
def create_phase_exam(
    module_id: int, data: QuizIn, db: Session = Depends(get_db)
):
    module = _get(db, TrackModule, module_id, "Module")

    if (
        db.query(Quiz)
        .filter(Quiz.module_id == module.id, Quiz.quiz_type == "phase_exam")
        .first()
    ):
        raise HTTPException(
            status_code=409, detail="This phase already has an examination"
        )

    quiz = Quiz(
        module_id=module.id,
        lesson_id=None,
        quiz_type="phase_exam",
        passing_score=70,
        **data.model_dump(
            exclude={"lesson_id", "module_id", "quiz_type", "passing_score"}
        ),
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return _quiz(quiz)


@router.get("/quizzes/{quiz_id}")
def get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    quiz = _get(db, Quiz, quiz_id, "Quiz")
    payload = _quiz(quiz)
    payload["questions"] = [
        _question(question)
        for question in sorted(quiz.questions, key=lambda q: q.order_index)
    ]
    return payload


@router.patch("/quizzes/{quiz_id}")
def update_quiz(quiz_id: int, data: QuizPatch, db: Session = Depends(get_db)):
    quiz = _get(db, Quiz, quiz_id, "Quiz")

    if data.passing_score is not None and quiz.quiz_type == "phase_exam":
        if data.passing_score < 70:
            raise HTTPException(
                status_code=400,
                detail="Phase examinations must keep a passing score of at least 70",
            )

    _apply(quiz, data)
    db.commit()
    return _quiz(quiz)


@router.delete("/quizzes/{quiz_id}", status_code=204)
def delete_quiz(quiz_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, Quiz, quiz_id, "Quiz"))
    db.commit()


@router.post("/quizzes/{quiz_id}/questions", status_code=201)
def add_question(
    quiz_id: int, data: QuestionIn, db: Session = Depends(get_db)
):
    quiz = _get(db, Quiz, quiz_id, "Quiz")
    payload = data.model_dump(exclude={"options"})
    question = QuizQuestion(quiz_id=quiz.id, **payload)

    for index, option in enumerate(data.options, start=1):
        question.options.append(
            QuizOption(
                text=option.text,
                is_correct=option.is_correct,
                order_index=option.order_index or index,
            )
        )

    db.add(question)
    _commit(db, "A question with that order already exists in this quiz")
    db.refresh(question)
    return _question(question)


@router.patch("/questions/{question_id}")
def update_question(
    question_id: int, data: QuestionPatch, db: Session = Depends(get_db)
):
    """Partial update. Sending ``options`` replaces the whole option set."""
    question = _get(db, QuizQuestion, question_id, "Question")
    _apply(question, data, exclude={"options"})

    if data.options is not None:
        for option in list(question.options):
            db.delete(option)

        db.flush()

        for index, option in enumerate(data.options, start=1):
            db.add(QuizOption(
                question_id=question.id,
                text=option.text,
                is_correct=option.is_correct,
                order_index=option.order_index or index,
            ))

    _commit(db, "A question with that order already exists in this quiz")
    db.refresh(question)
    return _question(question)


@router.delete("/questions/{question_id}", status_code=204)
def delete_question(question_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, QuizQuestion, question_id, "Question"))
    db.commit()


@router.post("/questions/{question_id}/options", status_code=201)
def add_option(
    question_id: int, data: OptionIn, db: Session = Depends(get_db)
):
    question = _get(db, QuizQuestion, question_id, "Question")
    option = QuizOption(question_id=question.id, **data.model_dump())
    db.add(option)
    _commit(db, "An option with that order already exists in this question")
    db.refresh(option)
    return {
        "id": option.id,
        "question_id": option.question_id,
        "text": option.text,
        "is_correct": option.is_correct,
        "order_index": option.order_index,
    }


@router.patch("/options/{option_id}")
def update_option(
    option_id: int, data: OptionPatch, db: Session = Depends(get_db)
):
    option = _get(db, QuizOption, option_id, "Option")
    _apply(option, data)
    _commit(db, "An option with that order already exists in this question")
    return {
        "id": option.id,
        "question_id": option.question_id,
        "text": option.text,
        "is_correct": option.is_correct,
        "order_index": option.order_index,
    }


@router.delete("/options/{option_id}", status_code=204)
def delete_option(option_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, QuizOption, option_id, "Option"))
    db.commit()





@router.get("/exercises")
def list_exercises(
    lesson_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Exercise)

    if lesson_id is not None:
        query = query.filter(Exercise.lesson_id == lesson_id)

    query = query.order_by(Exercise.order_index, Exercise.id)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_exercise(exercise) for exercise in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/lessons/{lesson_id}/exercises", status_code=201)
def create_exercise(
    lesson_id: int, data: ExerciseIn, db: Session = Depends(get_db)
):
    lesson = _get(db, Lesson, lesson_id, "Lesson")
    exercise = Exercise(
        lesson_id=lesson.id,
        **data.model_dump(exclude={"lesson_id"}),
    )
    db.add(exercise)
    db.commit()
    db.refresh(exercise)
    return _exercise(exercise)


@router.patch("/exercises/{exercise_id}")
def update_exercise(
    exercise_id: int, data: ExercisePatch, db: Session = Depends(get_db)
):
    exercise = _get(db, Exercise, exercise_id, "Exercise")
    _apply(exercise, data)
    db.commit()
    return _exercise(exercise)


@router.delete("/exercises/{exercise_id}", status_code=204)
def delete_exercise(exercise_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, Exercise, exercise_id, "Exercise"))
    db.commit()





@router.get("/projects")
def list_projects(
    track_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Project)

    if track_id is not None:
        query = query.filter(Project.track_id == track_id)

    query = query.order_by(Project.order_index, Project.id)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_project(project) for project in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/projects", status_code=201)
def create_project(data: ProjectIn, db: Session = Depends(get_db)):
    project = Project(**data.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return _project(project)


@router.patch("/projects/{project_id}")
def update_project(
    project_id: int, data: ProjectPatch, db: Session = Depends(get_db)
):
    project = _get(db, Project, project_id, "Project")
    _apply(project, data)
    db.commit()
    return _project(project)


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, Project, project_id, "Project"))
    db.commit()





@router.get("/badges")
def list_badges(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = (
        db.query(AchievementBadge)
        .filter(AchievementBadge.is_active.is_(True))
        .order_by(AchievementBadge.order_index, AchievementBadge.id)
    )
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [_badge(badge) for badge in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.post("/badges", status_code=201)
def create_badge(data: BadgeIn, db: Session = Depends(get_db)):
    if db.query(AchievementBadge).filter(
        AchievementBadge.slug == data.slug
    ).first():
        raise HTTPException(status_code=409, detail="Badge slug already exists")

    badge = AchievementBadge(**data.model_dump())
    db.add(badge)
    _commit(db, "A badge with that slug already exists")
    db.refresh(badge)
    return _badge(badge)


@router.patch("/badges/{badge_id}")
def update_badge(
    badge_id: int, data: BadgePatch, db: Session = Depends(get_db)
):
    badge = _get(db, AchievementBadge, badge_id, "Badge")
    _apply(badge, data)
    db.commit()
    return _badge(badge)


@router.delete("/badges/{badge_id}", status_code=204)
def delete_badge(badge_id: int, db: Session = Depends(get_db)):
    db.delete(_get(db, AchievementBadge, badge_id, "Badge"))
    db.commit()





@router.get("/project-submissions")
def list_project_submissions(
    project_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(ProjectSubmission)

    if project_id is not None:
        query = query.filter(ProjectSubmission.project_id == project_id)

    if status is not None:
        query = query.filter(ProjectSubmission.status == status)

    return [
        {
            "id": row.id,
            "user_id": row.user_id,
            "project_id": row.project_id,
            "content": row.content,
            "repository_url": row.repository_url,
            "live_url": row.live_url,
            "status": row.status,
            "score": row.score,
            "feedback": row.feedback,
            "submitted_at": row.submitted_at,
            "evaluated_at": row.evaluated_at,
        }
        for row in query.order_by(ProjectSubmission.submitted_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    ]


@router.patch("/project-submissions/{submission_id}")
def review_project_submission(
    submission_id: int,
    data: ProjectReviewIn,
    db: Session = Depends(get_db),
):
    from services import project_service

    submission = _get(db, ProjectSubmission, submission_id, "Submission")

    if data.status not in ("evaluated", "needs_revision", "submitted"):
        raise HTTPException(status_code=400, detail="Unknown status")

    project_service.mark_submission_status(
        db,
        submission,
        status=data.status,
        score=data.score,
        feedback=data.feedback,
    )
    db.commit()
    return {
        "id": submission.id,
        "status": submission.status,
        "score": submission.score,
        "feedback": submission.feedback,
    }


@router.get("/quizzes/{quiz_id}/attempts")
def quiz_attempts(
    quiz_id: int,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    _get(db, Quiz, quiz_id, "Quiz")
    attempts = (
        db.query(QuizAttempt)
        .filter(QuizAttempt.quiz_id == quiz_id)
        .order_by(QuizAttempt.submitted_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [
        {
            "id": attempt.id,
            "user_id": attempt.user_id,
            "score": attempt.score,
            "max_score": attempt.max_score,
            "percentage": attempt.percentage,
            "passed": attempt.passed,
            "submitted_at": attempt.submitted_at,
        }
        for attempt in attempts
    ]





@router.get("/students")
def list_students(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    students = (
        db.query(User)
        .order_by(User.id)
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [
        {
            "id": student.id,
            "full_name": student.full_name,
            "email": student.email,
            "avatar": student.avatar,
            "xp": student.xp,
            "level": student.level,
            "completed_lessons": db.query(LessonCompletion)
            .filter(LessonCompletion.user_id == student.id)
            .count(),
            "badges": db.query(UserBadge)
            .filter(UserBadge.user_id == student.id)
            .count(),
            "xp_events": db.query(XpTransaction)
            .filter(XpTransaction.user_id == student.id)
            .count(),
        }
        for student in students
    ]


@router.get("/students/{student_id}/progress")
def student_progress(student_id: int, db: Session = Depends(get_db)):
    student = _get(db, User, student_id, "Student")

    return {
        "user_id": student.id,
        "full_name": student.full_name,
        "xp": student.xp,
        "level": student.level,
        "completed_lessons": [
            {
                "lesson_id": row.lesson_id,
                "completed_at": row.completed_at,
            }
            for row in db.query(LessonCompletion)
            .filter(LessonCompletion.user_id == student.id)
            .order_by(LessonCompletion.completed_at)
            .all()
        ],
        "badges": [
            {
                "slug": award.badge.slug,
                "name": award.badge.name,
                "earned_at": award.earned_at,
            }
            for award in badge_service.user_badges(db, student.id)
        ],
        "quiz_attempts": [
            {
                "quiz_id": row.quiz_id,
                "percentage": row.percentage,
                "passed": row.passed,
                "submitted_at": row.submitted_at,
            }
            for row in db.query(QuizAttempt)
            .filter(QuizAttempt.user_id == student.id)
            .order_by(QuizAttempt.submitted_at.desc())
            .all()
        ],
        "project_submissions": [
            {
                "project_id": row.project_id,
                "status": row.status,
                "score": row.score,
                "submitted_at": row.submitted_at,
            }
            for row in db.query(ProjectSubmission)
            .filter(ProjectSubmission.user_id == student.id)
            .order_by(ProjectSubmission.submitted_at.desc())
            .all()
        ],
    }


@router.get("/stats")
def admin_stats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    total_users = db.query(User).count()
    suspended = db.query(User).filter(User.is_suspended.is_(True)).count()

    return {
        "tracks": db.query(LearningTrack).count(),
        "modules": db.query(TrackModule).count(),
        "lessons": db.query(Lesson).count(),
        "published_lessons": db.query(Lesson)
        .filter(Lesson.is_published.is_(True))
        .count(),
        "unpublished_lessons": db.query(Lesson)
        .filter(Lesson.is_published.is_(False))
        .count(),
        "students": total_users,
        "active_learners": db.query(User).filter(User.is_suspended.is_(False)).count(),
        "inactive_learners": suspended,
        "admins": db.query(User).filter(User.is_admin.is_(True)).count(),
        "lesson_completions": db.query(LessonCompletion).count(),
        "quiz_attempts": db.query(QuizAttempt).count(),
        "project_submissions": db.query(ProjectSubmission).count(),
        "pending_project_reviews": db.query(ProjectSubmission)
        .filter(ProjectSubmission.status == "submitted")
        .count(),
        "badges_awarded": db.query(UserBadge).count(),
        "xp_distributed": (db.query(func.coalesce(func.sum(User.xp), 0)).scalar() or 0),
        "recent_registrations_7d": db.query(User).filter(User.created_at >= week_ago).count(),
    }

@router.post("/announcements")
def send_platform_announcement(
    data: AnnouncementIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Send an opt-in platform announcement to eligible learners."""

    subject = data.subject.strip()
    content = data.content.strip()

    allowed, retry_after = security_service.check_rate_limit(
        db, "admin_announcement", str(admin.id)
    )

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many announcement attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    from services import communication_service

    result = communication_service.send_announcement(db, subject, content)

    return {
        "message": "Announcement processed.",
        "subject": subject,
        **result,
    }
# This file's contents are appended to routers/admin.py at build time by the agent.


def _audit(
    db: Session,
    admin: User,
    action: str,
    target_type: str | None = None,
    target_id: int | None = None,
    previous_value=None,
    new_value=None,
    reason: str | None = None,
) -> None:
    import json

    def _dump(value):
        if value is None:
            return None
        if isinstance(value, str):
            return value
        try:
            return json.dumps(value, default=str)
        except Exception:
            return str(value)

    db.add(
        AuditLog(
            admin_user_id=admin.id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            previous_value=_dump(previous_value),
            new_value=_dump(new_value),
            reason=reason,
        )
    )


SUPER_ADMIN_EMAIL = "cleftech02@gmail.com"


def _is_designated_super_admin(user: User) -> bool:
    return (user.email or "").strip().lower() == SUPER_ADMIN_EMAIL


def _role_of(user: User) -> str:
    if not user.is_admin:
        return "learner"
    return user.admin_role or "super_admin"


@router.get("/users")
def list_users(
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    level: int | None = Query(default=None),
    role: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    query = db.query(User)

    if q:
        like = f"%{q.strip()}%"
        query = query.filter(
            (User.full_name.ilike(like)) | (User.email.ilike(like)) | (User.username.ilike(like))
        )

    if status == "active":
        query = query.filter(User.is_suspended.is_(False))
    elif status == "suspended":
        query = query.filter(User.is_suspended.is_(True))

    if level is not None:
        query = query.filter(User.level == level)

    if role == "admin":
        query = query.filter(User.is_admin.is_(True))
    elif role == "learner":
        query = query.filter(User.is_admin.is_(False))

    total = query.count()
    items = (
        query.order_by(User.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "username": u.username,
                "email": u.email,
                "avatar": u.avatar,
                "xp": u.xp,
                "level": u.level,
                "is_verified": u.is_verified,
                "is_admin": u.is_admin,
                "admin_role": _role_of(u),
                "is_suspended": u.is_suspended,
                "suspended_reason": u.suspended_reason,
                "created_at": u.created_at,
                "completed_lessons": db.query(LessonCompletion)
                .filter(LessonCompletion.user_id == u.id)
                .count(),
                "badges": db.query(UserBadge)
                .filter(UserBadge.user_id == u.id)
                .count(),
            }
            for u in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@router.get("/users/{user_id}")
def get_user_detail(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = _get(db, User, user_id, "User")
    txns = (
        db.query(XpTransaction)
        .filter(XpTransaction.user_id == user.id)
        .order_by(XpTransaction.created_at.desc())
        .limit(50)
        .all()
    )
    return {
        "id": user.id,
        "full_name": user.full_name,
        "username": user.username,
        "email": user.email,
        "avatar": user.avatar,
        "xp": user.xp,
        "level": user.level,
        "hp": user.hp,
        "max_hp": user.max_hp,
        "is_verified": user.is_verified,
        "is_admin": user.is_admin,
        "admin_role": _role_of(user),
        "is_suspended": user.is_suspended,
        "suspended_reason": user.suspended_reason,
        "created_at": user.created_at,
        "xp_transactions": [
            {
                "id": t.id,
                "amount": t.amount,
                "source_type": t.source_type,
                "source_id": t.source_id,
                "created_at": t.created_at,
            }
            for t in txns
        ],
    }


@router.patch("/users/{user_id}")
def update_user(
    user_id: int,
    data: UserPatch,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = _get(db, User, user_id, "User")

    if _is_designated_super_admin(user):
        if data.is_admin is False:
            raise HTTPException(
                status_code=400, detail="Cannot remove the designated Super Admin"
            )
        if data.admin_role is not None and data.admin_role != "super_admin":
            raise HTTPException(
                status_code=400, detail="Cannot change the designated Super Admin role"
            )
        if data.is_suspended is True:
            raise HTTPException(
                status_code=400, detail="Cannot suspend the designated Super Admin"
            )

    previous = {
        "is_verified": user.is_verified,
        "is_admin": user.is_admin,
        "admin_role": user.admin_role,
        "is_suspended": user.is_suspended,
        "full_name": user.full_name,
    }

    if data.is_admin is False and user.is_admin:
        other_admins = (
            db.query(User)
            .filter(User.is_admin.is_(True), User.id != user.id)
            .count()
        )
        if other_admins == 0:
            raise HTTPException(
                status_code=400, detail="Cannot remove the last administrator"
            )

    if data.full_name is not None:
        user.full_name = data.full_name
    if data.is_verified is not None:
        user.is_verified = data.is_verified
    if data.is_admin is not None:
        user.is_admin = data.is_admin
        if not data.is_admin:
            user.admin_role = None
    if data.admin_role is not None:
        user.admin_role = data.admin_role
        if data.admin_role is not None:
            user.is_admin = True
    if data.is_suspended is not None:
        user.is_suspended = data.is_suspended
        if data.is_suspended:
            from datetime import datetime, timezone

            user.suspended_at = datetime.now(timezone.utc)
            user.suspended_reason = data.suspended_reason
        else:
            user.suspended_at = None
            user.suspended_reason = None
    elif data.suspended_reason is not None:
        user.suspended_reason = data.suspended_reason

    _audit(
        db,
        admin,
        "user.update",
        target_type="user",
        target_id=user.id,
        previous_value=previous,
        new_value={
            "is_verified": user.is_verified,
            "is_admin": user.is_admin,
            "admin_role": user.admin_role,
            "is_suspended": user.is_suspended,
            "full_name": user.full_name,
        },
        reason=data.suspended_reason,
    )
    db.commit()

    return {
        "id": user.id,
        "full_name": user.full_name,
        "is_verified": user.is_verified,
        "is_admin": user.is_admin,
        "admin_role": _role_of(user),
        "is_suspended": user.is_suspended,
        "suspended_reason": user.suspended_reason,
    }


@router.delete("/users/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    hard: bool = Query(default=False),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = _get(db, User, user_id, "User")

    if _is_designated_super_admin(user):
        raise HTTPException(
            status_code=400, detail="Cannot delete the designated Super Admin"
        )

    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")

    if user.is_admin:
        other_admins = (
            db.query(User)
            .filter(User.is_admin.is_(True), User.id != user.id)
            .count()
        )
        if other_admins == 0:
            raise HTTPException(
                status_code=400, detail="Cannot remove the last administrator"
            )

    try:
        if hard:
            db.delete(user)
        else:
            user.is_suspended = True
            from datetime import datetime, timezone

            user.suspended_at = datetime.now(timezone.utc)
            user.suspended_reason = "Soft-deleted by administrator"

        _audit(
            db,
            admin,
            "user.delete" if hard else "user.soft_delete",
            target_type="user",
            target_id=user_id,
            previous_value={"is_suspended": False},
            new_value={"hard": hard},
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot permanently delete this user because related records exist",
        )


@router.get("/users/{user_id}/xp")
def user_xp_history(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    _get(db, User, user_id, "User")
    rows = (
        db.query(XpTransaction)
        .filter(XpTransaction.user_id == user_id)
        .order_by(XpTransaction.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "amount": r.amount,
            "source_type": r.source_type,
            "source_id": r.source_id,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.post("/users/{user_id}/xp/adjust")
def adjust_user_xp(
    user_id: int,
    data: XpAdjustmentIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = _get(db, User, user_id, "User")

    if data.amount == 0:
        raise HTTPException(status_code=400, detail="Amount must not be zero")

    previous_xp = user.xp
    previous_level = user.level
    applied_amount = data.amount

    if data.amount > 0:
        from services import progress_service

        txn = progress_service.award_xp(
            db,
            user_id=user.id,
            amount=data.amount,
            source_type=data.source_type,
            source_id=0,
        )
        if txn is None:
            import time

            txn = progress_service.award_xp(
                db,
                user_id=user.id,
                amount=data.amount,
                source_type=data.source_type,
                source_id=int(time.time() * 1000) % 1000000,
            )
        if txn is None:
            raise HTTPException(status_code=409, detail="XP transaction conflict")
    else:
        amount = data.amount
        # Clamp so the balance never goes negative; record the actual delta.
        if amount < -user.xp:
            amount = -user.xp
        if amount == 0:
            raise HTTPException(status_code=400, detail="Nothing to deduct")
        applied_amount = amount
        import time

        txn = XpTransaction(
            user_id=user.id,
            amount=amount,
            source_type=data.source_type,
            source_id=int(time.time() * 1000) % 1000000,
        )
        db.add(txn)
        try:
            db.flush()
        except Exception:
            db.rollback()
            raise HTTPException(status_code=409, detail="XP transaction conflict")

        new_xp = user.xp + amount
        user.xp = new_xp
        user.level = 1 + max(new_xp, 0) // 100

    db.commit()
    db.refresh(user)

    _audit(
        db,
        admin,
        "xp.adjust",
        target_type="user",
        target_id=user.id,
        previous_value={"xp": previous_xp, "level": previous_level},
        new_value={"xp": user.xp, "level": user.level, "amount": data.amount},
        reason=data.reason,
    )
    db.commit()

    return {
        "user_id": user.id,
        "xp": user.xp,
        "level": user.level,
        "amount": applied_amount,
        "reason": data.reason,
    }


@router.get("/realms")
def admin_list_realms(db: Session = Depends(get_db)):
    return [
        {
            "id": r.id,
            "name": r.name,
            "slug": r.slug,
            "description": r.description,
            "order_index": r.order_index,
            "is_published": getattr(r, "is_published", True),
        }
        for r in db.query(Realm).order_by(Realm.order_index, Realm.id).all()
    ]


@router.post("/realms", status_code=201)
def admin_create_realm(data: RealmIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if db.query(Realm).filter(Realm.slug == data.slug).first():
        raise HTTPException(status_code=409, detail="Slug already exists")
    realm = Realm(
        name=data.name,
        slug=data.slug,
        description=data.description,
        order_index=data.order_index,
        image_url=data.image_url,
        xp_reward=data.xp_reward,
        is_available=data.is_available,
    )
    db.add(realm)
    _commit(db, "A realm with that slug already exists")
    db.refresh(realm)
    _audit(db, admin, "realm.create", target_type="realm", target_id=realm.id, new_value=data.model_dump())
    db.commit()
    return {"id": realm.id, "name": realm.name, "slug": realm.slug}


@router.patch("/realms/{realm_id}")
def admin_update_realm(realm_id: int, data: RealmPatch, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    realm = _get(db, Realm, realm_id, "Realm")
    previous = {"name": realm.name, "description": realm.description, "order_index": realm.order_index}
    if data.name is not None:
        realm.name = data.name
    if data.description is not None:
        realm.description = data.description
    if data.order_index is not None:
        realm.order_index = data.order_index
    if data.is_published is not None and hasattr(realm, "is_published"):
        realm.is_published = data.is_published
    db.commit()
    _audit(db, admin, "realm.update", target_type="realm", target_id=realm.id, previous_value=previous, new_value=data.model_dump(exclude_unset=True))
    db.commit()
    return {"id": realm.id, "name": realm.name, "slug": realm.slug}


@router.delete("/realms/{realm_id}", status_code=204)
def admin_delete_realm(realm_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    realm = _get(db, Realm, realm_id, "Realm")
    from model import LearningTrack, Lesson

    if db.query(LearningTrack).filter(LearningTrack.realm_id == realm_id).first() is not None:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a realm that still has learning tracks",
        )
    if db.query(Lesson).filter(Lesson.realm_id == realm_id).first() is not None:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a realm that still has lessons",
        )
    db.delete(realm)
    db.commit()
    _audit(db, admin, "realm.delete", target_type="realm", target_id=realm_id)
    db.commit()


@router.get("/audit-logs")
def list_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(AuditLog).order_by(AuditLog.created_at.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [
            {
                "id": a.id,
                "admin_user_id": a.admin_user_id,
                "action": a.action,
                "target_type": a.target_type,
                "target_id": a.target_id,
                "previous_value": a.previous_value,
                "new_value": a.new_value,
                "reason": a.reason,
                "created_at": a.created_at,
            }
            for a in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }

