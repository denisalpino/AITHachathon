"""
Database configuration and SQLAlchemy models for user data storage.
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from typing import List, Optional
import json

from core.settings import settings

# Create database engine
engine = create_engine(
    settings.user_database.postgres_connection_string,
    echo=True,  # Set to False in production
    pool_pre_ping=True,
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


class User(Base):
    """User model for storing basic user information."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), unique=True, index=True, nullable=False)  # Frontend user ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship to user profile
    profile = relationship("UserProfile", back_populates="user", uselist=False)


class HardSkill(Base):
    """Hard skill model."""
    __tablename__ = "hard_skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class SoftSkill(Base):
    """Soft skill model."""
    __tablename__ = "soft_skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class Tool(Base):
    """Tool model."""
    __tablename__ = "tools"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class Education(Base):
    """Education model."""
    __tablename__ = "educations"

    id = Column(Integer, primary_key=True, index=True)
    institution = Column(String(255), nullable=False)
    program = Column(String(255), nullable=False)
    level = Column(String(100), nullable=False)
    start_date = Column(String(10))  # YYYY-MM-DD format
    end_date = Column(String(10))    # YYYY-MM-DD format
    gpa = Column(String(10))
    key_subjects = Column(JSON)  # List of strings as JSON
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class Job(Base):
    """Job experience model."""
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(255), nullable=False)
    position = Column(String(255), nullable=False)
    responsibilities = Column(JSON, nullable=False)  # List of strings as JSON
    results = Column(JSON, nullable=False)          # List of strings as JSON
    grade = Column(String(50), nullable=False)
    start_date = Column(String(10))  # YYYY-MM-DD format
    end_date = Column(String(10))    # YYYY-MM-DD format
    format = Column(String(50))
    country = Column(String(100))
    city = Column(String(100))
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class Project(Base):
    """Project model."""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    responsibilities = Column(JSON, nullable=False)  # List of strings as JSON
    results = Column(JSON, nullable=False)          # List of strings as JSON
    grade = Column(String(50), nullable=False)
    start_date = Column(String(10))  # YYYY-MM-DD format
    end_date = Column(String(10))    # YYYY-MM-DD format
    format = Column(String(50))
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class Achievement(Base):
    """Achievement model."""
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)


class UserProfile(Base):
    """Main user profile model."""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="profile")
    hard_skills = relationship("HardSkill", backref="user_profile", cascade="all, delete-orphan")
    soft_skills = relationship("SoftSkill", backref="user_profile", cascade="all, delete-orphan")
    tools = relationship("Tool", backref="user_profile", cascade="all, delete-orphan")
    educations = relationship("Education", backref="user_profile", cascade="all, delete-orphan")
    jobs = relationship("Job", backref="user_profile", cascade="all, delete-orphan")
    projects = relationship("Project", backref="user_profile", cascade="all, delete-orphan")
    achievements = relationship("Achievement", backref="user_profile", cascade="all, delete-orphan")


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)


def init_user_if_not_exists(db, user_id: str) -> User:
    """Initialize user if they don't exist."""
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        user = User(user_id=user_id)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def get_or_create_user_profile(db, user_id: str) -> UserProfile:
    """Get or create user profile for the given user_id."""
    user = init_user_if_not_exists(db, user_id)

    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)

    return profile


# Import Pydantic models for compatibility
from models.user_profile import (
    HardSkill as PydanticHardSkill,
    SoftSkill as PydanticSoftSkill,
    Tool as PydanticTool,
    Education as PydanticEducation,
    Job as PydanticJob,
    Project as PydanticProject,
    Achievement as PydanticAchievement,
    UserProfile as PydanticUserProfile
)


def pydantic_to_sqlalchemy(pydantic_profile: PydanticUserProfile, db_profile: UserProfile, db):
    """Convert Pydantic UserProfile to SQLAlchemy models and save to database."""
    # Clear existing data
    db.query(HardSkill).filter(HardSkill.user_profile_id == db_profile.id).delete()
    db.query(SoftSkill).filter(SoftSkill.user_profile_id == db_profile.id).delete()
    db.query(Tool).filter(Tool.user_profile_id == db_profile.id).delete()
    db.query(Education).filter(Education.user_profile_id == db_profile.id).delete()
    db.query(Job).filter(Job.user_profile_id == db_profile.id).delete()
    db.query(Project).filter(Project.user_profile_id == db_profile.id).delete()
    db.query(Achievement).filter(Achievement.user_profile_id == db_profile.id).delete()

    # Add hard skills
    for skill in pydantic_profile.hard_skills:
        db_skill = HardSkill(name=skill.name, user_profile_id=db_profile.id)
        db.add(db_skill)

    # Add soft skills
    for skill in pydantic_profile.soft_skills:
        db_skill = SoftSkill(name=skill.name, user_profile_id=db_profile.id)
        db.add(db_skill)

    # Add tools
    for tool in pydantic_profile.tools:
        db_tool = Tool(name=tool.name, user_profile_id=db_profile.id)
        db.add(db_tool)

    # Add educations
    for edu in pydantic_profile.education:
        db_edu = Education(
            institution=edu.institution,
            program=edu.program,
            level=edu.level.value if hasattr(edu.level, 'value') else str(edu.level),
            start_date=edu.start_date,
            end_date=edu.end_date,
            gpa=str(edu.gpa) if edu.gpa else None,
            key_subjects=json.dumps(edu.key_subjects) if edu.key_subjects else None,
            user_profile_id=db_profile.id
        )
        db.add(db_edu)

    # Add jobs
    for job in pydantic_profile.experience:
        db_job = Job(
            company=job.company,
            position=job.position,
            responsibilities=json.dumps(job.responsibilities),
            results=json.dumps(job.results),
            grade=job.grade.value if hasattr(job.grade, 'value') else str(job.grade),
            start_date=job.start_date,
            end_date=job.end_date,
            format=str(job.format) if job.format else None,
            country=job.country,
            city=job.city,
            user_profile_id=db_profile.id
        )
        db.add(db_job)

    # Add projects
    for project in pydantic_profile.portfolio:
        db_project = Project(
            name=project.name,
            description=project.description,
            responsibilities=json.dumps(project.responsibilities),
            results=json.dumps(project.results),
            grade=project.grade.value if hasattr(project.grade, 'value') else str(project.grade),
            start_date=project.start_date,
            end_date=project.end_date,
            format=str(project.format) if project.format else None,
            user_profile_id=db_profile.id
        )
        db.add(db_project)

    # Add achievements
    for achievement in pydantic_profile.achievements:
        db_achievement = Achievement(
            title=achievement.title,
            description=achievement.description,
            user_profile_id=db_profile.id
        )
        db.add(db_achievement)

    db.commit()