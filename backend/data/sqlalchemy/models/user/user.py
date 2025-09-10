from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from ..base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), unique=True, index=True, nullable=False)  # Frontend user ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    cv = relationship("UserCV", backref="user", uselist=False, cascade="all, delete-orphan")
    gap = relationship("GapAnalysis", backref="user", uselist=False, cascade="all, delete-orphan")
    roadmap = relationship("Roadmap", backref="user", uselist=False, cascade="all, delete-orphan")