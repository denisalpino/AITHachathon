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
    deps: List[str] = Field(
        default_factory=list, description="ID шагов-зависимостей"
    )  # без каких шагов нельзя перейти к этому шагу
    tags: List[str] = Field(
        default_factory=list
    )  # классификация шагов по тематикам: NLP, Math и тд для удобства
    metrics: Optional[Dict[str, float]] = Field(
        None, description="Например: {'score': 0.8}"
    )  # на какую глубину пройдет тот или иной шаг от 0 до 1
    artifacts: List[RoadmapArtifact] = Field(default_factory=list)
    notes_user: Optional[str] = None
    logs: List[StepLog] = Field(
        default_factory=list
    )  # логи со временем как менялся статус работы над шагомё
    goal_ids: List[str] = Field(
        default_factory=list, description="ID целей, к которым относится этот шаг"
    )


class RoadmapGoal(
    BaseModel
):  # группируем шаги, связанные одной целью (условно, стать Middle инженером)
    id: str
    title: str
    description: Optional[str] = None
    target_roles: Optional[List[str]] = Field(
        None, description="К каким рекомендуемым ролям ведет цель?"
    )
    target_companies: Optional[List[str]] = None
    target_salary_unit: Optional[SalaryUnit] = None
    target_salary: Optional[int] = None
    due_date: Optional[date] = None
    priority: RoadmapGoalPriority = RoadmapGoalPriority.MEDIUM
    success_criteria: Optional[List[str]] = Field(None, description="Критерии успеха")


class Roadmap(BaseModel):
    goals: List[RoadmapGoal] = Field(default_factory=list)  # цели
    steps: List[RoadmapStep] = Field(default_factory=list)  # шаги
