from datetime import datetime
from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field
from schemes.realm import NodeState
class _ActivityBase(BaseModel):
    id: int
    order_index: int
    title: str | None = None
    description: str | None = None
    duration_seconds: int | None = None
class TextActivity(_ActivityBase):
    type: Literal["text"] = "text"
    content: str

    
class VideoActivity(_ActivityBase):
    type: Literal["video"] = "video"
    video_url: str | None = None
    captions_url: str | None = None
    poster_url: str | None = None


class ImageActivity(_ActivityBase):
    type: Literal["image"] = "image"
    image_url: str | None = None
    alt_text: str | None = None


class CodeActivity(_ActivityBase):
    type: Literal["code"] = "code"
    language: str | None = None
    code: str
    explanation: str | None = None
    expected_output: str | None = None


class QuizActivity(_ActivityBase):
    type: Literal["quiz"] = "quiz"
    quiz_id: int
    question_count: int
    passing_score: int
    xp_reward: int


class ExerciseActivity(_ActivityBase):
    type: Literal["exercise"] = "exercise"
    exercise_id: int
    language: str | None = None
    max_score: int
    xp_reward: int


class ProjectActivity(_ActivityBase):
    type: Literal["project"] = "project"
    project_id: int
    is_final: bool = False
    xp_reward: int = 0



Activity = Annotated[
    Union[
        TextActivity,
        VideoActivity,
        ImageActivity,
        CodeActivity,
        QuizActivity,
        ExerciseActivity,
        ProjectActivity,
    ],
    Field(discriminator="type"),
]


class LessonModuleSummary(BaseModel):
    id: int
    title: str
    order_index: int


class LessonDetailOut(BaseModel):
    """Everything the lesson screen needs, in configured order."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None = None
    content: str
    order_index: int
    xp_reward: int
    estimated_minutes: int | None = None
    state: NodeState
    locked: bool
    completed: bool
    is_required: bool
    module: LessonModuleSummary | None = None
    activities: list[Activity] = Field(default_factory=list)
    requirements: "LessonRequirementsOut"


class LessonRequirementsOut(BaseModel):
    """What still stands between the student and lesson completion."""

    quiz_required: bool = False
    quiz_passed: bool = False
    exercises_required: int = 0
    exercises_submitted: int = 0
    can_complete: bool = True
    missing: list[str] = Field(default_factory=list)


class ContentProgressIn(BaseModel):
    status: Literal["viewed", "completed"] = "viewed"
    progress_seconds: int | None = Field(default=None, ge=0)


class ContentProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    content_id: int
    status: str
    progress_seconds: int
    completed_at: datetime | None = None
    updated_at: datetime


class LessonQuizSummary(BaseModel):
    quiz_id: int
    title: str
    best_score: int | None = None
    best_percentage: int | None = None
    passed: bool
    attempts: int


class LessonExerciseSummary(BaseModel):
    exercise_id: int
    title: str
    submitted: bool
    status: str | None = None
    score: int | None = None
    submissions: int = 0


class LessonProgressOut(BaseModel):
    lesson_id: int
    state: NodeState
    completed: bool
    completed_content_ids: list[int] = Field(default_factory=list)
    content_progress: list[ContentProgressOut] = Field(default_factory=list)
    quizzes: list[LessonQuizSummary] = Field(default_factory=list)
    exercises: list[LessonExerciseSummary] = Field(default_factory=list)
    requirements: LessonRequirementsOut


class LessonDraftIn(BaseModel):
    """Payload for autosaving a lesson workspace draft."""

    files: list[dict] | None = None
    selected_tab: str | None = None
    hints_used: list | None = None
    # The version the client last saw. Omit on first save.
    base_version: int | None = None


class CourseMasteryOut(BaseModel):
    module_id: int
    mastery_percent: int
    mastery_level: str
    activities_percent: int
    practice_percent: int
    assessment_percent: int
    completed_lessons: int
    total_lessons: int
    submitted_exercises: int
    total_exercises: int
    exam_passed: bool
    project_submitted: bool


class DiagnosticResultOut(BaseModel):
    """Result of a server-verified diagnostic attempt."""

    module_id: int
    passed: bool
    percentage: int
    passing_score: int
    skipped_lesson_ids: list[int] = Field(default_factory=list)
    weak_objectives: list[str] = Field(default_factory=list)


class LessonDraftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lesson_id: int
    files: list | None = None
    selected_tab: str | None = None
    hints_used: list | None = None
    version: int
    updated_at: datetime


LessonDetailOut.model_rebuild()
