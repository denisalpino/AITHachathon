from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from sqlalchemy.orm import relationship

from ...base import Base
from ..enums import LanguageProficiencyEnum


class HardSkill(Base):
    __tablename__ = "hard_skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    score = Column(Integer, nullable=True)
    skills_id = Column(Integer, ForeignKey("skills.id"), nullable=False)


class SoftSkill(Base):
    __tablename__ = "soft_skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    score = Column(Integer, nullable=True)
    skills_id = Column(Integer, ForeignKey("skills.id"), nullable=False)


class Tool(Base):
    __tablename__ = "tools"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    score = Column(Integer, nullable=True)
    skills_id = Column(Integer, ForeignKey("skills.id"), nullable=False)


class Language(Base):
    __tablename__ = "languages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    level = Column(LanguageProficiencyEnum, nullable=False)
    skills_id = Column(Integer, ForeignKey("skills.id"), nullable=False)


class Skills(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    user_cv_id = Column(Integer, ForeignKey("user_cvs.id"), nullable=False)

    hard_skills = relationship("HardSkill", backref="skills", cascade="all, delete-orphan")
    soft_skills = relationship("SoftSkill", backref="skills", cascade="all, delete-orphan")
    tools = relationship("Tool", backref="skills", cascade="all, delete-orphan")
    languages = relationship("Language", backref="skills", cascade="all, delete-orphan")