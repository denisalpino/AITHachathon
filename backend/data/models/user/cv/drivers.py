from pydantic import BaseModel, Field


class Drivers(BaseModel):
    goal: str | None = Field(..., description="Постановки личностной цели")
    dream: str | None = Field(..., description="Постановка мечты")
    interests: list[str] | None = Field(
        ..., description="Список названий интересов (хобби/сфера/спорт и т.д.)"
    )
    