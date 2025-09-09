from pydantic import BaseModel, Field
from enum import Enum


class HardSkill(BaseModel):
    name:  str = Field(..., description="Название профессионального навыка")
    # score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)

class SoftSkill(BaseModel):
    name:  str = Field(..., description="Название личностного навыка")
    # score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)

class Tool(BaseModel):
    name:  str = Field(..., description="Название инструмента")
    # score: int | None = Field(..., description="Оценка навыка", gt=0, le=5, exclude=True)

class Skills(BaseModel):
    soft_skills: list[SoftSkill] = Field(..., description="Список софт-скиллов")
    hard_skills: list[HardSkill] = Field(..., description="Список хард-скиллов")
    tools:       list[HardSkill] = Field(..., description="Список инструментов")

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
    institution: str                     = Field(..., description="Название учебного заведения")
    program:     str                     = Field(..., description="Название программы обучения")
    level:       EducationLevel          = Field(..., description="Название учебного заведения (например, ВШМ СПбГУ)")
    start_date:  str | None              = Field(..., description="Дата начала обучения (формат: YYYY-mm-dd)")
    end_date:    str | None              = Field(..., description="Дата окончания обучения (формат: YYYY-mm-dd)")
    gpa:         float | None            = Field(..., description="Средний балл за период обучения")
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

class Format(str, Enum):
    INTERN = "Стажер"
    JUNIOR = "Младший специалист"
    MIDDLE = "Средний специалист"
    SENIOR = "Старший специалист"
    LEAD   = "Руководитель"

class Job(BaseModel):
    company:          str                    = Field(..., description="Название компании")
    position:         str                    = Field(..., description="Название роли")
    responsibilities: list[str]              = Field(..., description="Функции / обязанности")
    results:          list[str]              = Field(..., description="Личные профессиональные результаты")
    grade:            Grade                  = Field(..., description="Уровень должности")
    start_date:       str | None             = Field(..., description="Дата назначения на позицию (формат: YYYY-mm-dd)")
    end_date:         str | None             = Field(..., description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    format:           float | None           = Field(..., description="Средний балл за период обучения")
    hard_skills:      list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills:      list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools:            list[Tool] | None      = Field(..., description="Изученные инструменты")
    country:          list[Tool] | None      = Field(..., description="Страна пребывания во время работы или страна регистрации компании")
    city:             list[Tool] | None      = Field(..., description="Город пребывания во время работы")


class Project(BaseModel):
    name:             str                    = Field(..., description="Название проекта")
    description:      str                    = Field(..., description="Описание проекта")
    responsibilities: list[str]              = Field(..., description="Функции / обязанности")
    results:          list[str]              = Field(..., description="Личные профессиональные результаты")
    grade:            Grade                  = Field(..., description="Уровень должности")
    start_date:       str | None             = Field(..., description="Дата назначения на позицию (формат: YYYY-mm-dd)")
    end_date:         str | None             = Field(..., description="Дата увольнения/повышения (формат: YYYY-mm-dd)")
    format:           float | None           = Field(..., description="Средний балл за период обучения")
    hard_skills:      list[HardSkill] | None = Field(..., description="Полученные hard-скиллы")
    soft_skills:      list[SoftSkill] | None = Field(..., description="Полученные soft-скиллы")
    tools:            list[Tool] | None      = Field(..., description="Изученные инструменты")
    country:          list[Tool] | None      = Field(..., description="Страна пребывания во время работы или страна регистрации компании")
    city:             list[Tool] | None      = Field(..., description="Город пребывания во время работы")


class Achievement(BaseModel):
    title:       str = Field(..., description="Название достижения")
    description: str = Field(..., description="Подробное описание")

# Итоговый профиль
class UserProfile(BaseModel):
    soft_skills:  list[SoftSkill]   = Field(..., description="Список софт-скиллов")
    hard_skills:  list[HardSkill]   = Field(..., description="Список хард-скиллов")
    tools:        list[HardSkill]   = Field(..., description="Список инструментов")
    achievements: list[Achievement] = Field(..., description="Список достижений")
    education:    list[Education]   = Field(..., description="Список образовательного опыта")
    portfolio:    list[Project]     = Field(..., description="Портфолио проектов")
    experience:   list[Job]         = Field(..., description="Опыт работы")
