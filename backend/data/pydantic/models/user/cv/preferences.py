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
    name: str = Field(..., description="Название страны")
    cities: list[str] | None = Field(None, description="Список городов")


class JobPreferences(BaseModel):
    # TODO: Add smth cultural + sectoral + segmental (b2b, b2c, b2g, etc) + additional benefits
    grade: Grade = Field(..., description="Уровень должностных полномочий")
    format: JobFormat = Field(..., description="Формат работы")
    type: JobType = Field(..., description="Тип работы")
    salary_from: int | None = Field(None, description="Верхняя предполагаемая планка зарплаты")
    salary_to: int | None = Field(None, description="Нижняя предполагаемая планка зарплаты")
    salary_unit: SalaryUnit | None = Field(
        None, description="Базовая валюта, в которой исчисляется зарплата"
    )
    locations: Optional[List[Country]] = Field(None, description="Предпочтительные локации")
    industries: Optional[List[str]] = Field(
        None, description="Сферы интереса (FinTech, EdTech и т.д.)"
    )
    segments: Optional[List[str]] = Field(None, description="B2B/B2C/B2G и другие сегменты")
    company_size: Optional[List[CompanySize]] = Field(None, description="Размер компании")
    schedule: Optional[WorkSchedule] = Field(None, description="График работы")


class EducationPreferences(BaseModel):
    formats: Optional[List[EducationFormat]] = None
    topics: Optional[List[str]] = Field(None, description="Тематики/дисциплины")
    providers: Optional[List[str]] = Field(
        None, description="Платформы/университеты/площадки/авторы курсов"
    )
    duration_weeks_from: Optional[int] = None
    duration_weeks_to: Optional[int] = None
    price_from: Optional[int] = Field(None, description="Минимальная стоимость")
    price_to: Optional[int] = Field(None, description="Максимальная стоимость")
    price_unit: Optional[SalaryUnit] = None
    certificates_required: Optional[bool] = Field(
        None, description="Нужно ли подтверждение/сертификат"
    )


class Preferences(BaseModel):
    job: JobPreferences | None = Field(..., description="Предпочтения при выборе работы")
    education: EducationPreferences | None = Field(..., description="Образовательные предпочтения")
