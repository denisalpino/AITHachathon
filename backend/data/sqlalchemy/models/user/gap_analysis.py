from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from ..base import Base


class SkillGap(Base):
    __tablename__ = "skill_gaps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    current = Column(Integer, nullable=False)
    target = Column(Integer, nullable=False)
    delta = Column(Integer, nullable=False)
    gap_analysis_id = Column(Integer, ForeignKey("gap_analyses.id"), nullable=False)
    category = Column(String(50), nullable=False)  # 'hard_skills', 'soft_skills', 'tools'


class GapAnalysis(Base):
    __tablename__ = "gap_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    summary = Column(Text, nullable=True)

    skill_gaps = relationship("SkillGap", backref="gap_analysis", cascade="all, delete-orphan")