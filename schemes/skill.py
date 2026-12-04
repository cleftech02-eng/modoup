from pydantic import BaseModel, ConfigDict


class SkillOut(BaseModel):
    """One technology on the learning profile."""

    model_config = ConfigDict(from_attributes=True)

    technology: str
    completed_lessons: int
    total_lessons: int
    progress_percent: int
    level: int
