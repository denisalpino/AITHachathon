from pydantic import BaseModel, Field
from enum import Enum
from app.patcher import create_draft_container


class HardSkill(BaseModel):
    name:  str = Field(..., description="Название профессионального навыка")
    score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)

class SoftSkill(BaseModel):
    name:  str = Field(..., description="Название личностного навыка")
    score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)

class Tool(BaseModel):
    name:  str = Field(..., description="Название инструмента")
    score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)

class Skills(BaseModel):
    soft_skills: list[SoftSkill] = Field(..., description="Список софт-скиллов")
    hard_skills: list[HardSkill] = Field(..., description="Список хард-скиллов")
    tools:       list[Tool]      = Field(..., description="Список инструментов")

class EducationLevel(str, Enum):
    BACHALOR = "Бакалавриат"
    MASTER = "Магистр"
    DOCTOR = "Докторантура"
    POSTDOC = "Постдокторантура"
    LANGUAGE_COURSE = "Языковой курс"
    VOCATIONAL_COURSE = "Профессиональный курсй"
    ONLINE_COURSE = "Онлайн-курс"
    PROFESSIONAL_RETRAINING = "Профессиональная переподготовка"
    ADVANCED_TRAINING = "Повышение квалификации"
    WORKSHOPS = "Практические семинары, воркшопы"
    SEMINARS = "Семинары"

class Education(BaseModel):
    institution:  str                    = Field(..., description="Название учебного заведения")
    program:      str                    = Field(..., description="Название программы обучения")
    level:        EducationLevel         = Field(..., description="Название учебного заведения (например, ВШМ СПбГУ)")
    start_date:   str | None             = Field(..., description="Дата начала обучения (формат: YYYY-mm-dd)")
    end_date:     str | None             = Field(..., description="Дата окончания обучения (формат: YYYY-mm-dd)")
    gpa:          float | None           = Field(..., description="Средний балл за период обучения")
    key_subjects: list[str] | None       = Field(..., description="Ключевые дисциплины")
    hard_skills:  list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills:  list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools:        list[Tool] | None      = Field(..., description="Изученные инструменты")

class Grade(str, Enum):
    INTERN = "Стажер"
    JUNIOR = "Младший специалист"
    MIDDLE = "Средний специалист"
    SENIOR = "Старший специалист"
    LEAD   = "Руководитель"

class JobFormat(str, Enum):
    OFFICE   = "Офисный"
    REMOTE   = "Удаленный"
    HYBRID   = "Гибридный"
    PERIODIC = "Вахтовый"
    MOBILE   = "Разъездной"

class Job(BaseModel):
    company:          str                    = Field(..., description="Название компании")
    position:         str                    = Field(..., description="Название роли")
    responsibilities: list[str]              = Field(..., description="Функции / обязанности")
    results:          list[str]              = Field(..., description="Личные профессиональные результаты")
    grade:            Grade                  = Field(..., description="Уровень должностных полномочий")
    start_date:       str | None             = Field(..., description="Дата назначения на позицию (формат: YYYY-mm-dd)")
    end_date:         str | None             = Field(..., description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    format:           JobFormat | None       = Field(..., description="Формат работы")
    hard_skills:      list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills:      list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools:            list[Tool] | None      = Field(..., description="Изученные инструменты")
    country:          str | None             = Field(..., description="Страна пребывания во время работы или страна регистрации компании")
    city:             str | None             = Field(..., description="Город пребывания во время работы")


class Project(BaseModel):
    name:             str                    = Field(..., description="Название проекта")
    description:      str                    = Field(..., description="Описание проекта")
    responsibilities: list[str]              = Field(..., description="Функции / обязанности")
    results:          list[str]              = Field(..., description="Личные профессиональные результаты")
    grade:            Grade                  = Field(..., description="Уровень должности")
    start_date:       str | None             = Field(..., description="Дата назначения на позицию (формат: YYYY-mm-dd)")
    end_date:         str | None             = Field(..., description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    hard_skills:      list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills:      list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools:            list[Tool] | None      = Field(..., description="Изученные инструменты")

class Achievement(BaseModel):
    title:       str = Field(..., description="Название достижения")
    description: str = Field(..., description="Подробное описание")


class Drivers(BaseModel):
    goal:      str | None       = Field(..., description="Постановки личностной цели")
    dream:     str | None       = Field(..., description="Постановка мечты")
    interests: list[str] | None = Field(..., description="Список названий интересов (хобби/сфера/спорт и т.д.)")


# TODO: Add more types
class JobType(Enum):
    FULL_TIME = "Полная занятость"
    PART_TIME = "Частичная занятость"

# TODO: Add more units based on vacancies
class SalaryUnit(Enum):
    USD = "Доллар США"
    RUB = "Рубль"
    YEN = "Йена"
    ...

class Country(BaseModel):
    name:   str              = Field(..., description="Название страны")
    cities: list[str] | None = Field(None, description="Список городов")

# TODO: Add smth cultural + sectoral + segmental (b2b, b2c, b2g, etc) + additional benefits
class JobPreferences(BaseModel):
    grade:       Grade             = Field(..., description="Уровень должностных полномочий")
    format:      JobFormat         = Field(..., description="Формат работы")
    type:        JobType           = Field(..., description="Тип работы")
    salary_from: int | None        = Field(None, description="Верхняя предполагаемая планка зарплаты")
    salary_to:   int | None        = Field(None, description="Нижняя предполагаемая планка зарплаты")
    salary_unit: SalaryUnit | None = Field(None, description="Базовая валюта, в которой исчисляется зарплата")
    locations:   Country | None    = Field(None, description="Структура предпочтительных ")

class EducationFormat(Enum):
    ONLINE  = "Онлайн"
    HYBRID  = "Гибрид"
    OFFLINE = "Оффлайн"


# TODO: Add fields
class EducationPreferences(BaseModel):
    ...
    # Хз, период и размер платы сильно размыт, ибо мы можем предлагать и курсы, и программы ВУЗа
    price_from: int | None        = Field(None, description="Максимальная стоимость")
    price_to:   int | None        = Field(None, description="Минимальная стоимость")
    price_unit: SalaryUnit | None = Field(None, description="Базовая валюта, в которой исчисляется зарплата")


class Preferences(BaseModel):
    job:        JobPreferences | None       = Field(..., description="Предпочтения при выборе работы")
    education:  EducationPreferences | None = Field(..., description="Образовательные предпочтения")

# Итоговый профиль
class UserProfile(BaseModel):
    soft_skills:  list[SoftSkill]   = Field(..., description="Список софт-скиллов")
    hard_skills:  list[HardSkill]   = Field(..., description="Список хард-скиллов")
    tools:        list[Tool]        = Field(..., description="Список инструментов")
    achievements: list[Achievement] = Field(..., description="Список достижений")
    education:    list[Education]   = Field(..., description="Список образовательного опыта")
    portfolio:    list[Project]     = Field(..., description="Портфолио проектов")
    experience:   list[Job]         = Field(..., description="Опыт работы")
    drivers:      Drivers | None    = Field(..., description="Описание личных драйверов пользователя")
    preferences: list
