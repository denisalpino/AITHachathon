from typing import Optional, List
from pydantic import BaseModel, Field

from .enums import (
    Grade,
    JobFormat,
    JobType,
    SalaryUnit,
    CompanySize,
    WorkSchedule,
    EducationFormat,
)


class Country(BaseModel):
    name: str | None = Field(None, description="Название страны")
    cities: list[str] | None = Field(default_factory=list, description="Список городов")


class JobPreferences(BaseModel):
    # TODO: Add smth cultural + sectoral + segmental (b2b, b2c, b2g, etc) + additional benefits
    grade: Grade | None = Field(None, description="Уровень должностных полномочий")
    format: JobFormat | None = Field(None, description="Формат работы")
    type: JobType | None = Field(None, description="Тип работы")
    salary_from: int | None = Field(None, description="Верхняя предполагаемая планка зарплаты")
    salary_to: int | None = Field(None, description="Нижняя предполагаемая планка зарплаты")
    salary_unit: SalaryUnit | None = Field(
        None, description="Базовая валюта, в которой исчисляется зарплата"
    )
    locations: list[Country] | None = Field(default_factory=list, description="Предпочтительные локации")
    industries: list[str] | None = Field(
        default_factory=list, description="Сферы интереса (FinTech, EdTech и т.д.)"
    )
    segments: list[str] | None = Field(default_factory=list, description="B2B/B2C/B2G и другие сегменты")
    company_size: list[CompanySize] | None = Field(default_factory=list, description="Размер компании")
    schedule: WorkSchedule | None = Field(None, description="График работы")


class EducationPreferences(BaseModel):
    formats: list[EducationFormat] | None = Field(default_factory=list, description="Форматы обучения")
    topics: list[str] | None = Field(default_factory=list, description="Тематики/дисциплины")
    providers: list[str] | None = Field(
        default_factory=list, description="Платформы/университеты/площадки/авторы курсов"
    )
    duration_weeks_from: int | None = Field(None)
    duration_weeks_to: int | None = Field(None)
    price_from: int | None = Field(None, description="Минимальная стоимость")
    price_to: int | None = Field(None, description="Максимальная стоимость")
    price_unit: SalaryUnit | None = Field(None)
    certificates_required: bool | None = Field(
        None, description="Нужно ли подтверждение/сертификат"
    )


class Preferences(BaseModel):
    job: JobPreferences | None = Field(None, description="Предпочтения при выборе работы")
    education: EducationPreferences | None = Field(None, description="Образовательные предпочтения")
