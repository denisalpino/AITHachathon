from typing import Optional
from pydantic import BaseModel, Field

from .skills import Skills
from .skills_and_experience_confirmation import SkillsAndExperienceConfirmation
from .drivers import Drivers
from .preferences import Preferences


class UserCV(BaseModel):
    skills: Skills | None = Field(None, description="Навыки пользователя")
    skills_and_experience_confirmation: SkillsAndExperienceConfirmation | None = Field(
        None, description="Подтверждение навыков и опыта пользователя"
    )
    drivers: Drivers | None = Field(
        None, description="Описание личных целей и мотивации пользователя"
    )
    preferences: Preferences | None = Field(
        None, description="Предпочтения по работе и обучению"
    )
