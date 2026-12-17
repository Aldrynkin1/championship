from datetime import date
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class VacancyCreate(BaseModel):
    """Fields captured from a public vacancy or a manual import."""

    id_vacancy: str = Field(default_factory=lambda: str(uuid4()), min_length=1, description="ID объявления или локальный ID.")
    source: Literal["hh.ru", "avito.ru", "manual", "synthetic"] = "manual"
    company: str = "Не указано"
    position: str = Field(min_length=1)
    city: str = Field(min_length=1)
    salary_range: str = ""
    contract_type: Literal["gross", "net", "unknown"] = "unknown"
    schedule_graph: str = ""
    working_conditions: str = ""
    link: str = ""
    fixation_date: date = Field(default_factory=date.today)
    publication_date: date | None = None

    @field_validator("link")
    @classmethod
    def validate_link(cls, value: str) -> str:
        if value and not value.startswith(("https://", "http://")):
            raise ValueError("Ссылка должна начинаться с http:// или https://.")
        return value
