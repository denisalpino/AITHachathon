from typing import Optional, List
from pydantic import BaseModel, Field

from .cv.cv import UserCV
from .gap_analysis import GapAnalysis
from .roadmap import Roadmap


class User(BaseModel):
    # Main user information accquired during onboarding
    cv: UserCV | None = Field(None, description="Резюме пользователя")

    # Optional skill gap analysis to identify areas for improvement
    gap: GapAnalysis | None = Field(None, description="Анализ недостатков по навыкам")
    roadmap: Roadmap | None = Field(None, description="Roadmap: цели и шаги")
