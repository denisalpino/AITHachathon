from sqlalchemy import Column, Integer, String, JSON, ForeignKey
from sqlalchemy.orm import relationship

from ...base import Base
from ..enums import (
    GradeEnum,
    JobFormatEnum,
    JobTypeEnum,
    SalaryUnitEnum,
    CompanySizeEnum,
    WorkScheduleEnum,
    EducationFormatEnum,
)


class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    cities = Column(JSON, nullable=True)  # List of strings
    job_preferences_id = Column(Integer, ForeignKey("job_preferences.id"), nullable=False)


class JobPreferences(Base):
    __tablename__ = "job_preferences"

    id = Column(Integer, primary_key=True, index=True)
    grade = Column(GradeEnum, nullable=False)
    format = Column(JobFormatEnum, nullable=False)
    type = Column(JobTypeEnum, nullable=False)
    salary_from = Column(Integer, nullable=True)
    salary_to = Column(Integer, nullable=True)
    salary_unit = Column(SalaryUnitEnum, nullable=True)
    industries = Column(JSON, nullable=True)  # List of strings
    segments = Column(JSON, nullable=True)  # List of strings
    company_size = Column(JSON, nullable=True)  # List of CompanySize
    schedule = Column(WorkScheduleEnum, nullable=True)
    preferences_id = Column(Integer, ForeignKey("preferences.id"), nullable=False)

    locations = relationship("Country", backref="job_preferences", cascade="all, delete-orphan")


class EducationPreferences(Base):
    __tablename__ = "education_preferences"

    id = Column(Integer, primary_key=True, index=True)
    formats = Column(JSON, nullable=True)  # List of EducationFormat
    topics = Column(JSON, nullable=True)  # List of strings
    providers = Column(JSON, nullable=True)  # List of strings
    duration_weeks_from = Column(Integer, nullable=True)
    duration_weeks_to = Column(Integer, nullable=True)
    price_from = Column(Integer, nullable=True)
    price_to = Column(Integer, nullable=True)
    price_unit = Column(SalaryUnitEnum, nullable=True)
    certificates_required = Column(String(5), nullable=True)  # Boolean as string
    preferences_id = Column(Integer, ForeignKey("preferences.id"), nullable=False)


class Preferences(Base):
    __tablename__ = "preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_cv_id = Column(Integer, ForeignKey("user_cvs.id"), nullable=False)

    job = relationship("JobPreferences", backref="preferences", uselist=False, cascade="all, delete-orphan")
    education = relationship("EducationPreferences", backref="preferences", uselist=False, cascade="all, delete-orphan")