from sqlalchemy import Enum as SQLEnum
from enum import Enum


# Enums from cv/enums.py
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


class Grade(str, Enum):
    INTERN = "Стажер"
    JUNIOR = "Младший специалист"
    MIDDLE = "Средний специалист"
    SENIOR = "Старший специалист"
    LEAD = "Руководитель"


class JobFormat(str, Enum):
    OFFICE = "Офисный"
    REMOTE = "Удаленный"
    HYBRID = "Гибридный"
    PERIODIC = "Вахтовый"
    MOBILE = "Разъездной"


class LanguageProficiency(str, Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"
    NATIVE = "Native"


class JobType(str, Enum):
    FULL_TIME = "Полная занятость"
    PART_TIME = "Частичная занятость"
    CONTRACT = "Контракт"
    INTERNSHIP = "Стажировка"
    FREELANCE = "Фриланс"


class SalaryUnit(str, Enum):
    USD = "Доллар США"
    RUB = "Рубль"
    YEN = "Йена"


class CompanySize(str, Enum):
    MICRO = "1-10"
    SMALL = "11-50"
    MID = "51-250"
    LARGE = "251-1000"
    ENTERPRISE = "1000+"


class WorkSchedule(str, Enum):
    FLEX = "Гибкий"
    FIXED = "Фиксированный"
    SHIFT = "Сменный"


class EducationFormat(str, Enum):
    ONLINE = "Онлайн"
    HYBRID = "Гибрид"
    OFFLINE = "Оффлайн"


# Enums from main enums.py
class RoadmapGoalPriority(str, Enum):
    LOW = "Низкий"
    MEDIUM = "Средний"
    HIGH = "Высокий"


class RoadmapStepType(str, Enum):
    COURSE = "Курс"
    PROJECT = "Проект"
    CERTIFICATION = "Получение сертификата"
    APPLICATION = "Отклик/заявка"
    CONTENT = "Контент/пополнение портфолио"
    PRACTICE = "Практика"
    OTHER = "Другое"


class RoadmapStepStatus(str, Enum):
    PLANNED = "Запланировано"
    IN_PROGRESS = "В работе"
    BLOCKED = "Блокировка"
    DONE = "Готово"
    DROPPED = "Отменено"


# SQLAlchemy Enum types
EducationLevelEnum = SQLEnum(EducationLevel, name="education_level")
GradeEnum = SQLEnum(Grade, name="grade")
JobFormatEnum = SQLEnum(JobFormat, name="job_format")
LanguageProficiencyEnum = SQLEnum(LanguageProficiency, name="language_proficiency")
JobTypeEnum = SQLEnum(JobType, name="job_type")
SalaryUnitEnum = SQLEnum(SalaryUnit, name="salary_unit")
CompanySizeEnum = SQLEnum(CompanySize, name="company_size")
WorkScheduleEnum = SQLEnum(WorkSchedule, name="work_schedule")
EducationFormatEnum = SQLEnum(EducationFormat, name="education_format")
RoadmapGoalPriorityEnum = SQLEnum(RoadmapGoalPriority, name="roadmap_goal_priority")
RoadmapStepTypeEnum = SQLEnum(RoadmapStepType, name="roadmap_step_type")
RoadmapStepStatusEnum = SQLEnum(RoadmapStepStatus, name="roadmap_step_status")