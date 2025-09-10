from typing import Optional, List
from pydantic import BaseModel, Field


class SkillGap(BaseModel):
    name: str = Field(..., description="Навык")
    current: int = Field(
        ..., ge=0, le=5, description="Текущее значение"
    )  # grade of current skill proficiency
    target: int = Field(
        ..., ge=1, le=5, description="Целевое значение"
    )  # grade of desired skill proficiency
    delta: int = Field(
        ..., ge=0, le=5, description="Недостаток"
    )  # generate only those steps where delta > 0


class GapAnalysis(BaseModel):
    hard_skills: List[SkillGap] = Field(default_factory=list)
    soft_skills: List[SkillGap] = Field(default_factory=list)
    tools: List[SkillGap] = Field(default_factory=list)
    summary: Optional[str] = Field(None, description="Краткие выводы и приоритеты")
