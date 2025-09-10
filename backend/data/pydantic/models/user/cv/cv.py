from typing import Optional
from pydantic import BaseModel, Field

from .skills import Skills
from .skills_and_experience_confirmation import SkillsAndExperienceConfirmation
from .drivers import Drivers
from .preferences import Preferences


class UserCV(BaseModel):
    skills: Skills = Field(..., description="Навыки пользователя")
    skills_and_experience_confirmation: SkillsAndExperienceConfirmation = Field(
        ..., description="Подтверждение навыков и опыта пользователя"
    )
    drivers: Optional[Drivers] = Field(
        None, description="Описание личных целей и мотивации пользователя"
    )
    preferences: Optional[Preferences] = Field(
        None, description="Предпочтения по работе и обучению"
    )
