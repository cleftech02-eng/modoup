from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field
class TrackIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    slug: str = Field(min_length=1, max_length=80, pattern="^[a-z0-9-]+$")
    description: str | None = None
    image_url: str | None = Field(default=None, max_length=500)
    order_index: int = 0
    xp_reward: int = Field(default=0, ge=0)
    realm_id: int | None = None
    is_published: bool = True


class TrackPatch(BaseModel):
    name: str | None = None
    description: str | None = None
    image_url: str | None = None
    order_index: int | None = None
    xp_reward: int | None = Field(default=None, ge=0)
    realm_id: int | None = None
    is_published: bool | None = None


class ModuleIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None
    order_index: int = 0
    xp_reward: int = Field(default=0, ge=0)


class ModulePatch(BaseModel):
    title: str | None = None
    description: str | None = None
    order_index: int | None = None
    xp_reward: int | None = Field(default=None, ge=0)


class LessonIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None
    technology: str | None = Field(default=None, max_length=50)
    difficulty: str | None = Field(default=None, pattern="^(Beginner|Intermediate|Advanced)$")
    content: str = Field(min_length=1)
    order_index: int = 0
    xp_reward: int = Field(default=10, ge=0)
    is_required: bool = True
    is_published: bool = True
    estimated_minutes: int | None = Field(default=None, ge=1)
    require_quiz_pass: bool = True
    require_exercise_submission: bool = True


class LessonPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    technology: str | None = Field(default=None, max_length=50)
    difficulty: str | None = Field(default=None, pattern="^(Beginner|Intermediate|Advanced)$")
    content: str | None = None
    order_index: int | None = None
    xp_reward: int | None = Field(default=None, ge=0)
    is_required: bool | None = None
    is_published: bool | None = None
    estimated_minutes: int | None = None
    require_quiz_pass: bool | None = None
    require_exercise_submission: bool | None = None


class ContentIn(BaseModel):
    content_type: Literal[
        "text", "video", "image", "code", "quiz", "exercise", "project"
    ]
    title: str | None = None
    description: str | None = None
    order_index: int = 0
    is_published: bool = True
    body: str | None = None
    media_url: str | None = Field(default=None, max_length=500)
    alt_text: str | None = Field(default=None, max_length=300)
    video_url: str | None = Field(default=None, max_length=500)
    captions_url: str | None = Field(default=None, max_length=500)
    language: str | None = Field(default=None, max_length=40)
    code: str | None = None
    expected_output: str | None = None
    duration_seconds: int | None = Field(default=None, ge=0)
    extra_data: dict | None = None
    quiz_id: int | None = None
    exercise_id: int | None = None
    project_id: int | None = None


class ContentPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    order_index: int | None = None
    is_published: bool | None = None
    body: str | None = None
    media_url: str | None = None
    alt_text: str | None = None
    video_url: str | None = None
    captions_url: str | None = None
    language: str | None = None
    code: str | None = None
    expected_output: str | None = None
    duration_seconds: int | None = None
    extra_data: dict | None = None


class OptionIn(BaseModel):
    text: str = Field(min_length=1)
    is_correct: bool = False
    order_index: int = 0


class OptionPatch(BaseModel):
    text: str | None = Field(default=None, min_length=1)
    is_correct: bool | None = None
    order_index: int | None = None


class QuestionIn(BaseModel):
    prompt: str = Field(min_length=1)
    question_type: Literal["single", "multiple"] = "single"
    explanation: str | None = None
    order_index: int = 0
    points: int = Field(default=1, ge=1)
    options: list[OptionIn] = Field(default_factory=list)


class QuestionPatch(BaseModel):
    """Partial update. ``options`` replaces the whole option set when sent."""

    prompt: str | None = Field(default=None, min_length=1)
    question_type: Literal["single", "multiple"] | None = None
    explanation: str | None = None
    order_index: int | None = None
    points: int | None = Field(default=None, ge=1)
    options: list[OptionIn] | None = None


class QuizIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    passing_score: int = Field(default=70, ge=0, le=100)
    xp_reward: int = Field(default=10, ge=0)
    order_index: int = 0
    is_published: bool = True
    lesson_id: int | None = None
    module_id: int | None = None
    quiz_type: Literal["lesson", "phase_exam"] = "lesson"


class QuizPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    passing_score: int | None = Field(default=None, ge=0, le=100)
    xp_reward: int | None = Field(default=None, ge=0)
    order_index: int | None = None
    is_published: bool | None = None


class ExerciseIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    instructions: str = Field(min_length=1)
    language: str | None = None
    starter_code: str | None = None
    expected_output: str | None = None
    submission_requirements: str | None = None
    max_score: int = Field(default=100, ge=1)
    evaluation_criteria: list[str] | None = None
    xp_reward: int = Field(default=10, ge=0)
    order_index: int = 0
    is_published: bool = True
    lesson_id: int | None = None


class ExercisePatch(BaseModel):
    title: str | None = None
    description: str | None = None
    instructions: str | None = None
    language: str | None = None
    starter_code: str | None = None
    expected_output: str | None = None
    submission_requirements: str | None = None
    max_score: int | None = Field(default=None, ge=1)
    evaluation_criteria: list[str] | None = None
    xp_reward: int | None = Field(default=None, ge=0)
    order_index: int | None = None
    is_published: bool | None = None


class ProjectIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    instructions: str | None = None
    objectives: list[str] | None = None
    requirements: list[str] | None = None
    recommended_technologies: list[str] | None = None
    evaluation_criteria: list[str] | None = None
    submission_format: str | None = None
    track_id: int | None = None
    module_id: int | None = None
    lesson_id: int | None = None
    is_final: bool = False
    xp_reward: int = Field(default=0, ge=0)
    order_index: int = 0
    is_published: bool = True


class ProjectPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    instructions: str | None = None
    objectives: list[str] | None = None
    requirements: list[str] | None = None
    recommended_technologies: list[str] | None = None
    evaluation_criteria: list[str] | None = None
    submission_format: str | None = None
    xp_reward: int | None = Field(default=None, ge=0)
    order_index: int | None = None
    is_published: bool | None = None
    is_final: bool | None = None


class BadgeIn(BaseModel):
    slug: str = Field(min_length=1, max_length=80, pattern="^[a-z0-9-]+$")
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1)
    icon: str = "award"
    category: Literal["lesson", "phase", "track", "special"] = "lesson"
    criteria: dict
    order_index: int = 0
    is_active: bool = True


class BadgePatch(BaseModel):
    name: str | None = None
    description: str | None = None
    icon: str | None = None
    category: str | None = None
    criteria: dict | None = None
    order_index: int | None = None
    is_active: bool | None = None


class AnnouncementIn(BaseModel):
    subject: str = Field(min_length=1, max_length=150)
    content: str = Field(min_length=1, max_length=10000)


class ProjectReviewIn(BaseModel):
    status: str
    score: int | None = Field(default=None, ge=0, le=100)
    feedback: str | None = None


class UserPatch(BaseModel):
    is_verified: bool | None = None
    is_admin: bool | None = None
    admin_role: str | None = None
    is_suspended: bool | None = None
    suspended_reason: str | None = None
    full_name: str | None = None


class XpAdjustmentIn(BaseModel):
    amount: int = Field(..., description="Signed XP amount; negative to deduct")
    reason: str = Field(min_length=1, max_length=500)
    source_type: str = Field(default="admin_adjustment", min_length=1, max_length=40)


class RealmIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    slug: str = Field(min_length=1, max_length=50, pattern="^[a-z0-9-]+$")
    description: str = Field(min_length=1)
    order_index: int = 0
    image_url: str | None = None
    xp_reward: int = Field(default=0, ge=0)
    is_available: bool = True


class RealmPatch(BaseModel):
    name: str | None = None
    description: str | None = None
    order_index: int | None = None
    is_published: bool | None = None


class AuditLogOut(BaseModel):
    id: int
    admin_user_id: int | None = None
    action: str
    target_type: str | None = None
    target_id: int | None = None
    previous_value: str | None = None
    new_value: str | None = None
    reason: str | None = None
    created_at: datetime | None = None

    class Config:
        from_attributes = True
