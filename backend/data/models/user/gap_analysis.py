from typing import Optional, List
from pydantic import BaseModel, Field


class SkillGap(BaseModel):
    name: str | None = Field(None, description="Навык")
    current: int | None = Field(
        None, ge=0, le=5, description="Текущее значение"
    )  # grade of current skill proficiency
    target: int | None = Field(
        None, ge=1, le=5, description="Целевое значение"
    )  # grade of desired skill proficiency
    delta: int | None = Field(
        None, ge=0, le=5, description="Недостаток"
    )  # generate only those steps where delta > 0


class GapAnalysis(BaseModel):
    hard_skills: list[SkillGap] | None = Field(default_factory=list)
    soft_skills: list[SkillGap] | None = Field(default_factory=list)
    tools: list[SkillGap] | None = Field(default_factory=list)
    summary: str | None = Field(None, description="Краткие выводы и приоритеты")
