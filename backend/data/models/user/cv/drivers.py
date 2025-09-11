from pydantic import BaseModel, Field


class Drivers(BaseModel):
    goal: str | None = Field(None, description="Постановки личностной цели")
    dream: str | None = Field(None, description="Постановка мечты")
    interests: list[str] | None = Field(
        default_factory=list, description="Список названий интересов (хобби/сфера/спорт и т.д.)"
    )
    