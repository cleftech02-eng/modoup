from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from auth.dependencies import require_admin
from database import get_db
from model import (
    AchievementBadge,
    RecoveryAudit,
    RecoveryCode,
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
)
from services import badge_service
from services import security_service
from services.recovery_service import issue_recovery_code
from schemes.auth import AssistedRecoveryRequest, AssistedRecoveryOut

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
def admin_stats(db: Session = Depends(get_db)):
    return {
        "tracks": db.query(LearningTrack).count(),
        "modules": db.query(TrackModule).count(),
        "lessons": db.query(Lesson).count(),
        "published_lessons": db.query(Lesson)
        .filter(Lesson.is_published.is_(True))
        .count(),
        "students": db.query(User).count(),
        "lesson_completions": db.query(LessonCompletion).count(),
        "quiz_attempts": db.query(QuizAttempt).count(),
        "project_submissions": db.query(ProjectSubmission).count(),
        "badges_awarded": db.query(UserBadge).count(),
    }

@router.post(
    "/recovery/issue",
    response_model=AssistedRecoveryOut,
    status_code=200,
)
def assisted_recovery(
    data: AssistedRecoveryRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
):
    """Administrator-assisted recovery for users who lost their code.

    Requires an admin. Records an audit row (who, when, why). Never exposes
    passwords or prior codes. Issues a fresh code, invalidating the previous one
    and revoking existing sessions.
    """

    from fastapi import Request as _Request

    # Rate-limit assisted recovery per administrator.
    allowed, retry_after = security_service.check_rate_limit(
        db, "admin_recovery", str(current_admin.id)
    )

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many recovery attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    # Resolve the target account.
    from sqlalchemy import func

    identifier = data.identifier.strip()

    if "@" in identifier:
        user = db.query(User).filter(
            func.lower(User.email) == identifier.lower()
        ).first()
    else:
        user = db.query(User).filter(
            func.lower(User.username) == identifier.lower()
        ).first()

    if user is None:
        raise HTTPException(status_code=404, detail="Account not found")

    # Issue a new code (invalidates the previous one).
    new_code = issue_recovery_code(db, user)

    # Revoke existing sessions.
    user.token_version = (user.token_version or 0) + 1
    db.add(user)

    # Audit record.
    client_ip = None
    try:
        from services.security_service import get_client_ip

        client_ip = get_client_ip(request) if request is not None else None
    except Exception:  # noqa: BLE001
        client_ip = None

    audit = RecoveryAudit(
        user_id=user.id,
        admin_user_id=current_admin.id,
        reason=data.reason.strip(),
        verification_method=data.verification_method.strip(),
        verification_confirmed=data.verification_confirmed,
        verification_notes=(data.verification_notes or "").strip() or None,
        client_ip=client_ip,
    )

    db.add(audit)
    db.commit()
    db.refresh(audit)

    return AssistedRecoveryOut(
        audit_id=audit.id,
        user_id=user.id,
        username=user.username,
        recovery_code=new_code,
        message=(
            "Relay this code to the user through a verified channel. "
            "It will not be shown again."
        ),
    )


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
