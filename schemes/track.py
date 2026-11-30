"""Learning track schemas: catalogue, detail and progress."""

from pydantic import BaseModel, Field

from schemes.realm import NodeState


class TrackSummary(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None = None
    image_url: str | None = None
    order_index: int
    xp_reward: int
    module_count: int
    lesson_count: int
    completed_lessons: int
    progress_percent: int


class TrackLessonOut(BaseModel):
    id: int
    title: str
    description: str | None = None
    order_index: int
    xp_reward: int
    estimated_minutes: int | None = None
    state: NodeState
    locked: bool
    completed: bool


class TrackProjectSummary(BaseModel):
    id: int
    title: str
    description: str | None = None
    is_final: bool
    xp_reward: int
    submitted: bool
    submission_status: str | None = None
    score: int | None = None


class TrackModuleOut(BaseModel):
    id: int
    title: str
    description: str | None = None
    order_index: int
    xp_reward: int
    total_lessons: int
    completed_lessons: int
    progress_percent: int
    is_completed: bool
    lessons: list[TrackLessonOut] = Field(default_factory=list)
    projects: list[TrackProjectSummary] = Field(default_factory=list)


class TrackDetailOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None = None
    image_url: str | None = None
    order_index: int
    xp_reward: int
    total_lessons: int
    completed_lessons: int
    progress_percent: int
    is_completed: bool
    modules: list[TrackModuleOut] = Field(default_factory=list)
    projects: list[TrackProjectSummary] = Field(default_factory=list)


class ModuleProgressOut(BaseModel):
    module_id: int
    title: str
    total_lessons: int
    completed_lessons: int
    progress_percent: int
    is_completed: bool


class TrackProgressOut(BaseModel):
    track_id: int
    name: str
    slug: str
    total_lessons: int
    completed_lessons: int
    progress_percent: int
    is_completed: bool
    total_projects: int
    completed_projects: int
    modules: list[ModuleProgressOut] = Field(default_factory=list)
