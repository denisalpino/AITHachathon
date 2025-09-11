from typing import List
from pydantic import BaseModel, Field

from .enums import LanguageProficiency


class HardSkill(BaseModel):
    name: str = Field(..., description="Название профессионального навыка")
    score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)


class SoftSkill(BaseModel):
    name: str = Field(..., description="Название личностного навыка")
    score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)


class Tool(BaseModel):
    name: str = Field(..., description="Название инструмента")
    score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)


class Language(BaseModel):
    name: str
    level: LanguageProficiency


class Skills(BaseModel):
    soft_skills: list[SoftSkill] = Field(..., description="Список софт-скиллов")
    hard_skills: list[HardSkill] = Field(..., description="Список хард-скиллов")
    tools: list[Tool] = Field(..., description="Список инструментов")
    languages: List[Language] = Field(default_factory=list, description="Языки и уровень владения")
