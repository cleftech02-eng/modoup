from pydantic import BaseModel, ConfigDict
from schemes.realm import NodeState
class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    content: str
    technology: str | None = None
    difficulty: str | None = None
    order_index: int
    completed: bool = False
    state: NodeState
    locked: bool
class CompleteOut(BaseModel):
    message: str
    completed_lessons: int
    hp: int
    level: int
