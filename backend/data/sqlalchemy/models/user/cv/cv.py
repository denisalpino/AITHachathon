from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

from ...base import Base


class UserCV(Base):
    __tablename__ = "user_cvs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    skills = relationship("Skills", backref="user_cv", uselist=False, cascade="all, delete-orphan")
    skills_and_experience_confirmation = relationship("SkillsAndExperienceConfirmation", backref="user_cv", uselist=False, cascade="all, delete-orphan")
    drivers = relationship("Drivers", backref="user_cv", uselist=False, cascade="all, delete-orphan")
    preferences = relationship("Preferences", backref="user_cv", uselist=False, cascade="all, delete-orphan")