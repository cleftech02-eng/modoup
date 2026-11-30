"""Project and project-submission schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    track_id: int | None = None
    module_id: int | None = None
    lesson_id: int | None = None
    title: str
    description: str | None = None
    instructions: str | None = None
    objectives: list[str] | None = None
    requirements: list[str] | None = None
    recommended_technologies: list[str] | None = None
    evaluation_criteria: list[str] | None = None
    submission_format: str | None = None
    is_final: bool
    xp_reward: int
    order_index: int

    submitted: bool = False
    submission_status: str | None = None
    score: int | None = None


class ProjectSubmissionIn(BaseModel):
    content: str = Field(min_length=1, max_length=50_000)
    repository_url: str | None = Field(default=None, max_length=500)
    live_url: str | None = Field(default=None, max_length=500)


class ProjectSubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    project_id: int
    content: str
    repository_url: str | None = None
    live_url: str | None = None
    submitted_at: datetime
    status: str
    score: int | None = None
    feedback: str | None = None
    evaluated_at: datetime | None = None
    xp_awarded: int = 0
