from enum import Enum
from app.patcher import create_draft_container
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl
from datetime import date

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
    links:            Optional[List[HttpUrl]]= Field(None, description="Портфолио/репозитории/публикации/статьи/личный сайт")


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
    links:            Optional[List[HttpUrl]]= Field(None, description="GitHub/Demo проекта/Страничка описания проекта")

class Achievement(BaseModel):
    title:       str = Field(..., description="Название достижения")
    description: str = Field(..., description="Подробное описание")

class Language(BaseModel):
    name: str
    level: LanguageProficiency

class LanguageProficiency(str, Enum):
    A1="A1"; A2="A2"; B1="B1"; B2="B2"; C1="C1"; C2="C2"; NATIVE="Native"

class Drivers(BaseModel):
    goal:      str | None       = Field(..., description="Постановки личностной цели")
    dream:     str | None       = Field(..., description="Постановка мечты")
    interests: list[str] | None = Field(..., description="Список названий интересов (хобби/сфера/спорт и т.д.)")

class JobType(str, Enum):
    FULL_TIME = "Полная занятость"
    PART_TIME = "Частичная занятость"
    CONTRACT  = "Контракт"
    INTERNSHIP = "Стажировка"
    FREELANCE = "Фриланс"

# TODO: Add more units based on vacancies
class SalaryUnit(Enum):
    USD = "Доллар США"
    RUB = "Рубль"
    YEN = "Йена"
    ...

class Country(BaseModel):
    name:   str              = Field(..., description="Название страны")
    cities: list[str] | None = Field(None, description="Список городов")

class CompanySize(str, Enum):
    MICRO="1-10"; SMALL="11-50"; MID="51-250"; LARGE="251-1000"; ENTERPRISE="1000+"

class WorkSchedule(str, Enum):
    FLEX="Гибкий"; FIXED="Фиксированный"; SHIFT="Сменный"

# TODO: Add smth cultural + sectoral + segmental (b2b, b2c, b2g, etc) + additional benefits
class JobPreferences(BaseModel):
    grade:       Grade             = Field(..., description="Уровень должностных полномочий")
    format:      JobFormat         = Field(..., description="Формат работы")
    type:        JobType           = Field(..., description="Тип работы")
    salary_from: int | None        = Field(None, description="Верхняя предполагаемая планка зарплаты")
    salary_to:   int | None        = Field(None, description="Нижняя предполагаемая планка зарплаты")
    salary_unit: SalaryUnit | None = Field(None, description="Базовая валюта, в которой исчисляется зарплата")
    locations:   Optional[List[Country]] = Field(None, description="Предпочтительные локации")
    industries:  Optional[List[str]]     = Field(None, description="Сферы интереса (FinTech, EdTech и т.д.)")
    segments:    Optional[List[str]]     = Field(None, description="B2B/B2C/B2G и другие сегменты")
    company_size:Optional[List[CompanySize]] = Field(None, description="Размер компании")
    schedule:    Optional[WorkSchedule]  = Field(None, description="График работы")

class EducationFormat(Enum):
    ONLINE  = "Онлайн"
    HYBRID  = "Гибрид"
    OFFLINE = "Оффлайн"

class EducationPreferences(BaseModel):
    formats: Optional[List[EducationFormat]] = None
    topics:  Optional[List[str]] = Field(None, description="Тематики/дисциплины")
    providers: Optional[List[str]] = Field(None, description="Платформы/университеты/площадки/авторы курсов")
    duration_weeks_from: Optional[int] = None
    duration_weeks_to: Optional[int] = None
    price_from: Optional[int] = Field(None, description="Минимальная стоимость")
    price_to:   Optional[int] = Field(None, description="Максимальная стоимость")
    price_unit: Optional[SalaryUnit] = None
    certificates_required: Optional[bool] = Field(None, description="Нужно ли подтверждение/сертификат")

class Preferences(BaseModel):
    job:        JobPreferences | None       = Field(..., description="Предпочтения при выборе работы")
    education:  EducationPreferences | None = Field(..., description="Образовательные предпочтения")

class RoadmapGoalPriority(str, Enum):
    LOW="Низкий"; MEDIUM="Средний"; HIGH="Высокий"

class RoadmapStepType(str, Enum):
    COURSE="Курс"
    PROJECT="Проект"
    CERTIFICATION="Получение сертификата"
    APPLICATION="Отклик/заявка"
    CONTENT="Контент/пополнение портфолио"
    PRACTICE="Практика"
    OTHER="Другое"

class RoadmapStepStatus(str, Enum):
    PLANNED="Запланировано"
    IN_PROGRESS="В работе"
    BLOCKED="Блокировка"
    DONE="Готово"
    DROPPED="Отменено"

class StepLog(BaseModel):
    timestamp: date
    status: RoadmapStepStatus
    note: Optional[str] = None

class RoadmapArtifact(BaseModel):
    kind: str = Field(..., description="Тип артефакта: ссылка на репозиторий или другой файл")
    url: Optional[HttpUrl] = None
    meta: Optional[Dict[str, Any]] = None

class RoadmapStep(BaseModel):
    id: str = Field(..., description="ID шага")
    title: str
    type: RoadmapStepType
    status: RoadmapStepStatus = RoadmapStepStatus.PLANNED
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    effort_hours: Optional[int] = Field(None, description="Оценка трудоемкости шага в часах")
    deps: List[str] = Field(default_factory=list, description="ID шагов-зависимостей") #без каких шагов нельзя перейти к этому шагу
    tags: List[str] = Field(default_factory=list) #классификация шагов по тематикам: NLP, Math и тд для удобства 
    metrics: Optional[Dict[str, float]] = Field(None, description="Например: {'score': 0.8}") #на какую глубину пройдет тот или иной шаг от 0 до 1
    artifacts: List[RoadmapArtifact] = Field(default_factory=list)
    notes_user: Optional[str] = None
    logs: List[StepLog] = Field(default_factory=list) #логи со временем как менялся статус работы над шагомё
    goal_ids: List[str] = Field(default_factory=list, description="ID целей, к которым относится этот шаг")


class RoadmapGoal(BaseModel): #группируем шаги, связанные одной целью (условно, стать Middle инженером)
    id: str
    title: str
    description: Optional[str] = None
    target_roles: Optional[List[str]] = Field(None, description="К каким рекомендуемым ролям ведет цель?")
    target_companies: Optional[List[str]] = None
    target_salary_unit: Optional[SalaryUnit] = None
    target_salary: Optional[int] = None
    due_date: Optional[date] = None
    priority: RoadmapGoalPriority = RoadmapGoalPriority.MEDIUM
    success_criteria: Optional[List[str]] = Field(None, description="Критерии успеха")

class Roadmap(BaseModel):
    goals: List[RoadmapGoal] = Field(default_factory=list) #цели
    steps: List[RoadmapStep] = Field(default_factory=list) #шаги

class SkillGap(BaseModel):
    name: str = Field(..., description="Навык")
    current: int = Field(..., ge=0, le=5, description="Текущее значение") #оценка текущего навыка в каком-то интервале — (0,10), например
    target: int = Field(..., ge=1, le=5, description="Целевое значение") #целевая оценка навыка после закрытия гэпа
    delta: int = Field(..., ge=0, le=5, description="Недостаток") #генерировать только те шаги, где delta > 0

class GapAnalysis(BaseModel):
    hard_skills: List[SkillGap] = Field(default_factory=list)
    soft_skills: List[SkillGap] = Field(default_factory=list)
    tools: List[SkillGap] = Field(default_factory=list)
    summary: Optional[str] = Field(None, description="Краткие выводы и приоритеты")

# Итоговый профиль
class UserProfile(BaseModel):
    
    # 1) Навыки — чем уже обладает пользователь для проверки gap
    soft_skills:  List[SoftSkill]   = Field(default_factory=list, description="Soft Skills")
    hard_skills:  List[HardSkill]   = Field(default_factory=list, description="Hard Skills")
    tools:        List[Tool]        = Field(default_factory=list, description="Инструменты")
    languages:    List[Language]    = Field(default_factory=list, description="Языки и уровень владения")

    # 2) Подтверждение навыков и опыта пользователя
    achievements: List[Achievement] = Field(default_factory=list, description="Достижения")
    education:    List[Education]   = Field(default_factory=list, description="Образование")
    portfolio:    List[Project]     = Field(default_factory=list, description="Портфолио проектов")
    experience:   List[Job]         = Field(default_factory=list, description="Опыт работы")

    # 3) Мотивация и предпочтения
    drivers:      Optional[Drivers]     = Field(None, description="Описание личных целей и мотивации пользователя")
    preferences:  Optional[Preferences] = Field(None, description="Предпочтения по работе и обучению")

    # 4) План развития и нехватка навыков
    gap:      Optional[GapAnalysis] = Field(None, description="Анализ недостатков по навыкам")
    roadmap:  Roadmap               = Field(default_factory=Roadmap, description="Roadmap: цели и шаги")
