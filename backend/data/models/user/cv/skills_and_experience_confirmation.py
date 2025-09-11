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
    level: EducationLevel = Field(..., description="Уровень образования")
    start_date: str | None = Field(None, description="Дата начала обучения (формат: YYYY-mm-dd)")
    end_date: str | None = Field(None, description="Дата окончания обучения (формат: YYYY-mm-dd)")
    gpa: float | None = Field(None, description="Средний балл за период обучения")
    key_subjects: list[str] | None = Field(default_factory=list, description="Ключевые дисциплины")
    hard_skills: list[HardSkill] | None = Field(default_factory=list, description="Полученные hard-скиллы")
    soft_skills: list[SoftSkill] | None = Field(default_factory=list, description="Полученные soft-скиллы")
    tools: list[Tool] | None = Field(default_factory=list, description="Изученные инструменты")


class Job(BaseModel):
    company: str = Field(..., description="Название компании")
    position: str = Field(..., description="Название роли")
    responsibilities: list[str] | None = Field(default_factory=list, description="Функции / обязанности")
    results: list[str] | None = Field(default_factory=list, description="Личные профессиональные результаты")
    grade: Grade | None = Field(None, description="Уровень должностных полномочий")
    start_date: str | None = Field(
        None, description="Дата назначения на позицию (формат: YYYY-mm-dd)"
    )
    end_date: str | None = Field(None, description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    format: JobFormat | None = Field(None, description="Формат работы")
    hard_skills: list[HardSkill] | None = Field(None, description="Полученные hard-скиллы")
    soft_skills: list[SoftSkill] | None = Field(None, description="Полученные soft-скиллы")
    tools: list[Tool] | None = Field(default_factory=list, description="Изученные инструменты")
    country: str | None = Field(
        None, description="Страна пребывания во время работы или страна регистрации компании"
    )
    city: str | None = Field(None, description="Город пребывания во время работы")
    links: list[HttpUrl] | None = Field(
        default_factory=list, description="Портфолио/репозитории/публикации/статьи/личный сайт"
    )


class Project(BaseModel):
    name: str = Field(..., description="Название проекта")
    description: str | None = Field(None, description="Описание проекта")
    responsibilities: list[str] | None = Field(default_factory=list, description="Функции / обязанности")
    results: list[str] | None = Field(default_factory=list, description="Личные профессиональные результаты")
    grade: Grade | None = Field(None, description="Уровень должности")
    start_date: str | None = Field(
        None, description="Дата назначения на позицию (формат: YYYY-mm-dd)"
    )
    end_date: str | None = Field(None, description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    hard_skills: list[HardSkill] | None = Field(default_factory=list, description="Полученные hard-скиллы")
    soft_skills: list[SoftSkill] | None = Field(default_factory=list, description="Полученные soft-скиллы")
    tools: list[Tool] | None = Field(default_factory=list, description="Изученные инструменты")
    links: list[HttpUrl] | None = Field(
        default_factory=list, description="GitHub/Demo проекта/Страничка описания проекта"
    )


class Achievement(BaseModel):
    title: str = Field(..., description="Название достижения")
    description: str | None = Field(None, description="Подробное описание")


class SkillsAndExperienceConfirmation(BaseModel):
    achievements: list[Achievement] | None = Field(default_factory=list, description="Достижения")
    education: list[Education] | None = Field(default_factory=list, description="Образование")
    portfolio: list[Project] | None = Field(default_factory=list, description="Портфолио проектов")
    experience: list[Job] | None = Field(default_factory=list, description="Опыт работы")
