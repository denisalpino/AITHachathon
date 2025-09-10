from typing import Optional, List
from pydantic import BaseModel, Field, HttpUrl

from .enums import (
    EducationLevel,
    Grade,
    JobFormat,
)
from .skills import HardSkill, SoftSkill, Tool


class Education(BaseModel):
    institution: str = Field(..., description="Название учебного заведения")
    program: str = Field(..., description="Название программы обучения")
    level: EducationLevel = Field(
        ..., description="Название учебного заведения (например, ВШМ СПбГУ)"
    )
    start_date: str | None = Field(..., description="Дата начала обучения (формат: YYYY-mm-dd)")
    end_date: str | None = Field(..., description="Дата окончания обучения (формат: YYYY-mm-dd)")
    gpa: float | None = Field(..., description="Средний балл за период обучения")
    key_subjects: list[str] | None = Field(..., description="Ключевые дисциплины")
    hard_skills: list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills: list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools: list[Tool] | None = Field(..., description="Изученные инструменты")


class Job(BaseModel):
    company: str = Field(..., description="Название компании")
    position: str = Field(..., description="Название роли")
    responsibilities: list[str] = Field(..., description="Функции / обязанности")
    results: list[str] = Field(..., description="Личные профессиональные результаты")
    grade: Grade = Field(..., description="Уровень должностных полномочий")
    start_date: str | None = Field(
        ..., description="Дата назначения на позицию (формат: YYYY-mm-dd)"
    )
    end_date: str | None = Field(..., description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    format: JobFormat | None = Field(..., description="Формат работы")
    hard_skills: list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills: list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools: list[Tool] | None = Field(..., description="Изученные инструменты")
    country: str | None = Field(
        ..., description="Страна пребывания во время работы или страна регистрации компании"
    )
    city: str | None = Field(..., description="Город пребывания во время работы")
    links: Optional[List[HttpUrl]] = Field(
        None, description="Портфолио/репозитории/публикации/статьи/личный сайт"
    )


class Project(BaseModel):
    name: str = Field(..., description="Название проекта")
    description: str = Field(..., description="Описание проекта")
    responsibilities: list[str] = Field(..., description="Функции / обязанности")
    results: list[str] = Field(..., description="Личные профессиональные результаты")
    grade: Grade = Field(..., description="Уровень должности")
    start_date: str | None = Field(
        ..., description="Дата назначения на позицию (формат: YYYY-mm-dd)"
    )
    end_date: str | None = Field(..., description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    hard_skills: list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills: list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools: list[Tool] | None = Field(..., description="Изученные инструменты")
    links: Optional[List[HttpUrl]] = Field(
        None, description="GitHub/Demo проекта/Страничка описания проекта"
    )


class Achievement(BaseModel):
    title: str = Field(..., description="Название достижения")
    description: str = Field(..., description="Подробное описание")


class SkillsAndExperienceConfirmation(BaseModel):
    achievements: List[Achievement] = Field(default_factory=list, description="Достижения")
    education: List[Education] = Field(default_factory=list, description="Образование")
    portfolio: List[Project] = Field(default_factory=list, description="Портфолио проектов")
    experience: List[Job] = Field(default_factory=list, description="Опыт работы")
