from sqlalchemy import Column, Integer, String, Text, Date, JSON, ForeignKey
from sqlalchemy.orm import relationship

from ..base import Base
from .enums import (
    RoadmapGoalPriorityEnum,
    RoadmapStepTypeEnum,
    RoadmapStepStatusEnum,
    SalaryUnitEnum,
)


class StepLog(Base):
    __tablename__ = "step_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(Date, nullable=False)
    status = Column(RoadmapStepStatusEnum, nullable=False)
    note = Column(Text, nullable=True)
    roadmap_step_id = Column(Integer, ForeignKey("roadmap_steps.id"), nullable=False)


class RoadmapArtifact(Base):
    __tablename__ = "roadmap_artifacts"

    id = Column(Integer, primary_key=True, index=True)
    kind = Column(String(255), nullable=False)
    url = Column(String(500), nullable=True)
    meta = Column(JSON, nullable=True)
    roadmap_step_id = Column(Integer, ForeignKey("roadmap_steps.id"), nullable=False)


class RoadmapStep(Base):
    __tablename__ = "roadmap_steps"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    type = Column(RoadmapStepTypeEnum, nullable=False)
    status = Column(RoadmapStepStatusEnum, nullable=False)
    start_date = Column(Date, nullable=True)
    due_date = Column(Date, nullable=True)
    effort_hours = Column(Integer, nullable=True)
    deps = Column(JSON, nullable=True)  # List of strings
    tags = Column(JSON, nullable=True)  # List of strings
    metrics = Column(JSON, nullable=True)  # Dict
    notes_user = Column(Text, nullable=True)
    goal_ids = Column(JSON, nullable=True)  # List of strings
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id"), nullable=False)

    logs = relationship("StepLog", backref="roadmap_step", cascade="all, delete-orphan")
    artifacts = relationship("RoadmapArtifact", backref="roadmap_step", cascade="all, delete-orphan")


class RoadmapGoal(Base):
    __tablename__ = "roadmap_goals"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_roles = Column(JSON, nullable=True)  # List of strings
    target_companies = Column(JSON, nullable=True)  # List of strings
    target_salary_unit = Column(SalaryUnitEnum, nullable=True)
    target_salary = Column(Integer, nullable=True)
    due_date = Column(Date, nullable=True)
    priority = Column(RoadmapGoalPriorityEnum, nullable=False)
    success_criteria = Column(JSON, nullable=True)  # List of strings
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id"), nullable=False)


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    goals = relationship("RoadmapGoal", backref="roadmap", cascade="all, delete-orphan")
    steps = relationship("RoadmapStep", backref="roadmap", cascade="all, delete-orphan")