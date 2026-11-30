"""Exercise and project submission schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ExerciseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lesson_id: int | None = None
    title: str
    description: str | None = None
    instructions: str
    language: str | None = None
    starter_code: str | None = None
    expected_output: str | None = None
    submission_requirements: str | None = None
    max_score: int
    evaluation_criteria: list[str] | None = None
    xp_reward: int
    order_index: int


class ExerciseSubmissionIn(BaseModel):
    content: str = Field(min_length=1, max_length=50_000)
    repository_url: str | None = Field(default=None, max_length=500)
    language: str | None = Field(default=None, max_length=40)


class ExerciseSubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    exercise_id: int
    content: str
    repository_url: str | None = None
    language: str | None = None
    submitted_at: datetime
    status: str
    score: int | None = None
    feedback: str | None = None
    evaluated_at: datetime | None = None

    xp_awarded: int = 0
