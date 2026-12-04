from typing import Literal
from pydantic import BaseModel, ConfigDict
class RealmOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    description: str | None = None
    order_index: int
    image_url: str | None = None
    is_available: bool
    prerequisite_realm_id: int | None = None
    xp_reward: int


class RealmSelect(BaseModel):
    realm_id: int


class RealmSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str



NodeState = Literal["locked", "available", "in_progress", "completed"]


class RealmNode(BaseModel):
    """One lesson position on the realm map."""

    lesson_id: int
    title: str
    description: str | None = None
    order_index: int
    is_required: bool
    xp_reward: int
    state: NodeState
    # The phase the lesson belongs to, so the lesson board can draw stages.
    module_id: int | None = None
    module_title: str | None = None


class RealmProgressOut(BaseModel):
    total_lessons: int
    required_lessons: int
    optional_lessons: int
    completed_lessons: int
    required_completed: int
    optional_completed: int
    progress_percent: int
    is_completed: bool


class RealmMapOut(BaseModel):
    realm: RealmOut
    is_unlocked: bool
    lock_reason: str | None = None
    prerequisite_realm: RealmSummary | None = None
    progress: RealmProgressOut
    nodes: list[RealmNode]
