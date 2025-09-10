from sqlalchemy import Column, Integer, String, JSON, ForeignKey

from ...base import Base


class Drivers(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    goal = Column(String(500), nullable=True)
    dream = Column(String(500), nullable=True)
    interests = Column(JSON, nullable=True)  # List of strings
    user_cv_id = Column(Integer, ForeignKey("user_cvs.id"), nullable=False)