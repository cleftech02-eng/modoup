"""Phase examination, attempt history and achievement schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class PhaseStatusOut(BaseModel):
    module_id: int
    title: str
    description: str | None = None
    order_index: int
    lessons_total: int
    lessons_completed: int
    progress_percent: int
    unlocked: bool
    lock_reason: str | None = None
    exam_id: int | None = None
    exam_passed: bool
    exam_passing_score: int
    project_id: int | None = None
    project_submitted: bool
    project_status: str | None = None
    completed: bool


class ExamAvailabilityOut(BaseModel):
    module_id: int
    module_title: str
    exam_id: int | None = None
    exam_title: str | None = None
    passing_score: int
    question_count: int
    xp_reward: int
    lessons_total: int
    lessons_completed: int
    lessons_remaining: int
    phase_unlocked: bool
    phase_completed: bool
    exam_passed: bool
    available: bool
    reasons: list[str] = Field(default_factory=list)


class ExamAnswerResultOut(BaseModel):
    """Per-question feedback, returned only after submission."""

    question_id: int
    prompt: str
    selected_option_ids: list[int]
    correct_option_ids: list[int]
    is_correct: bool
    points_awarded: int
    explanation: str | None = None


class ExamAttemptOut(BaseModel):
    attempt_id: int
    quiz_id: int
    score: int
    max_score: int
    percentage: int
    passing_score: int
    passed: bool
    submitted_at: datetime


class ExamResultOut(BaseModel):
    attempt_id: int
    quiz_id: int
    score: int
    max_score: int
    percentage: int
    passing_score: int
    passed: bool
    xp_awarded: int
    xp_total: int
    submitted_at: datetime
    results: list[ExamAnswerResultOut]
    badges_awarded: list[str] = Field(default_factory=list)


class BadgeOut(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    icon: str
    category: str


class EarnedBadgeOut(BadgeOut):
    earned_at: datetime


class BadgeSummaryOut(BaseModel):
    id: int
    slug: str
    name: str
    icon: str
    earned_at: datetime
