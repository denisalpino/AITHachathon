from pydantic import BaseModel, Field

from .enums import LanguageProficiency


class HardSkill(BaseModel):
    name: str = Field(..., description="Название профессионального навыка")
    score: int | None = Field(None, description="Оценка навыка", gt=0, le=5)


class SoftSkill(BaseModel):
    name: str = Field(..., description="Название личностного навыка")
    score: int | None = Field(None, description="Оценка навыка", gt=0, le=5)


class Tool(BaseModel):
    name: str = Field(..., description="Название инструмента")
    score: int | None = Field(None, description="Оценка навыка", gt=0, le=5)


class Language(BaseModel):
    name: str = Field(..., description="Название языка")
    level: LanguageProficiency | None = Field(None, description="Уровень владения языком")


class Skills(BaseModel):
    soft_skills: list[SoftSkill] | None = Field(default_factory=list, description="Список софт-скиллов")
    hard_skills: list[HardSkill] | None  = Field(default_factory=list, description="Список хард-скиллов")
    tools: list[Tool] | None  = Field(default_factory=list, description="Список инструментов")
    languages: list[Language] | None  = Field(default_factory=list, description="Языки и уровень владения")
