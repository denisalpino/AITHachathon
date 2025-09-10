from sqlalchemy import Column, Integer, String, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from ...base import Base
from ..enums import EducationLevelEnum, GradeEnum, JobFormatEnum


class Education(Base):
    __tablename__ = "educations"

    id = Column(Integer, primary_key=True, index=True)
    institution = Column(String(255), nullable=False)
    program = Column(String(255), nullable=False)
    level = Column(EducationLevelEnum, nullable=False)
    start_date = Column(String(10), nullable=True)
    end_date = Column(String(10), nullable=True)
    gpa = Column(String(10), nullable=True)
    key_subjects = Column(JSON, nullable=True)
    skills_and_experience_confirmation_id = Column(Integer, ForeignKey("skills_and_experience_confirmations.id"), nullable=False)

    # For hard_skills, soft_skills, tools - they are lists of HardSkill etc., but since HardSkill is separate, perhaps use JSON or separate tables
    # For simplicity, use JSON
    hard_skills = Column(JSON, nullable=True)
    soft_skills = Column(JSON, nullable=True)
    tools = Column(JSON, nullable=True)


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(255), nullable=False)
    position = Column(String(255), nullable=False)
    responsibilities = Column(JSON, nullable=False)
    results = Column(JSON, nullable=False)
    grade = Column(GradeEnum, nullable=False)
    start_date = Column(String(10), nullable=True)
    end_date = Column(String(10), nullable=True)
    format = Column(JobFormatEnum, nullable=True)
    hard_skills = Column(JSON, nullable=True)
    soft_skills = Column(JSON, nullable=True)
    tools = Column(JSON, nullable=True)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    links = Column(JSON, nullable=True)  # List of URLs
    skills_and_experience_confirmation_id = Column(Integer, ForeignKey("skills_and_experience_confirmations.id"), nullable=False)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    responsibilities = Column(JSON, nullable=False)
    results = Column(JSON, nullable=False)
    grade = Column(GradeEnum, nullable=False)
    start_date = Column(String(10), nullable=True)
    end_date = Column(String(10), nullable=True)
    hard_skills = Column(JSON, nullable=True)
    soft_skills = Column(JSON, nullable=True)
    tools = Column(JSON, nullable=True)
    links = Column(JSON, nullable=True)  # List of URLs
    skills_and_experience_confirmation_id = Column(Integer, ForeignKey("skills_and_experience_confirmations.id"), nullable=False)


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    skills_and_experience_confirmation_id = Column(Integer, ForeignKey("skills_and_experience_confirmations.id"), nullable=False)


class SkillsAndExperienceConfirmation(Base):
    __tablename__ = "skills_and_experience_confirmations"

    id = Column(Integer, primary_key=True, index=True)
    user_cv_id = Column(Integer, ForeignKey("user_cvs.id"), nullable=False)

    achievements = relationship("Achievement", backref="skills_and_experience_confirmation", cascade="all, delete-orphan")
    educations = relationship("Education", backref="skills_and_experience_confirmation", cascade="all, delete-orphan")
    projects = relationship("Project", backref="skills_and_experience_confirmation", cascade="all, delete-orphan")
    jobs = relationship("Job", backref="skills_and_experience_confirmation", cascade="all, delete-orphan")