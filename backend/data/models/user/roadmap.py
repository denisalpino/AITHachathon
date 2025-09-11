from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl
from datetime import date

from .enums import (
    RoadmapGoalPriority,
    RoadmapStepType,
    RoadmapStepStatus,
)
from .cv.enums import SalaryUnit


class StepLog(BaseModel):
    timestamp: date | None = Field(None)
    status: RoadmapStepStatus | None = Field(None)
    note: str | None = Field(None)


class RoadmapArtifact(BaseModel):
    kind: str | None = Field(None, description="Тип артефакта: ссылка на репозиторий или другой файл")
    url: HttpUrl | None = Field(None)
    meta: dict[str, Any] | None = Field(None)


class RoadmapStep(BaseModel):
    id: str | None = Field(None, description="ID шага")
    title: str | None = Field(None)
    type: RoadmapStepType | None = Field(None)
    status: RoadmapStepStatus | None = Field(RoadmapStepStatus.PLANNED)
    start_date: date | None = Field(None)
    due_date: date | None = Field(None)
    effort_hours: int | None = Field(None, description="Оценка трудоемкости шага в часах")
    deps: list[str] | None = Field(
        default_factory=list, description="ID шагов-зависимостей"
    )  # без каких шагов нельзя перейти к этому шагу
    tags: list[str] | None = Field(
        default_factory=list
    )  # классификация шагов по тематикам: NLP, Math и тд для удобства
    metrics: dict[str, float] | None = Field(
        None, description="Например: {'score': 0.8}"
    )  # на какую глубину пройдет тот или иной шаг от 0 до 1
    artifacts: list[RoadmapArtifact] | None = Field(default_factory=list)
    notes_user: str | None = Field(None)
    logs: list[StepLog] | None = Field(
        default_factory=list
    )  # логи со временем как менялся статус работы над шагомё
    goal_ids: list[str] | None = Field(
        default_factory=list, description="ID целей, к которым относится этот шаг"
    )


class RoadmapGoal(
    BaseModel
):  # группируем шаги, связанные одной целью (условно, стать Middle инженером)
    id: str | None = Field(None)
    title: str | None = Field(None)
    description: str | None = Field(None)
    target_roles: list[str] | None = Field(
        default_factory=list, description="К каким рекомендуемым ролям ведет цель?"
    )
    target_companies: list[str] | None = Field(default_factory=list)
    target_salary_unit: SalaryUnit | None = Field(None)
    target_salary: int | None = Field(None)
    due_date: date | None = Field(None)
    priority: RoadmapGoalPriority | None = Field(RoadmapGoalPriority.MEDIUM)
    success_criteria: list[str] | None = Field(default_factory=list, description="Критерии успеха")


class Roadmap(BaseModel):
    goals: list[RoadmapGoal] | None = Field(default_factory=list)  # цели
    steps: list[RoadmapStep] | None = Field(default_factory=list)  # шаги
