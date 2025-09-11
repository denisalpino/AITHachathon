from enum import Enum


class EducationLevel(str, Enum):
    BACHALOR = "Бакалавриат"
    MASTER = "Магистр"
    DOCTOR = "Докторантура"
    POSTDOC = "Постдокторантура"
    LANGUAGE_COURSE = "Языковой курс"
    VOCATIONAL_COURSE = "Профессиональный курс"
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
    # TODO: Add more units based on vacancies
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
