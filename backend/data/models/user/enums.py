from enum import Enum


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
