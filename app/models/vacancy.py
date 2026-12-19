from datetime import date
from typing import Literal
from urllib.parse import urlsplit
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class VacancyCreate(BaseModel):
    """Fields captured from a public vacancy or a manual import."""

    id_vacancy: str = Field(default_factory=lambda: str(uuid4()), min_length=1, description="ID объявления или локальный ID.")
    source: Literal["hh.ru", "avito.ru", "trudvsem.ru", "manual", "synthetic"] = "manual"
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

    @field_validator("id_vacancy", "position", "city", mode="before")
    @classmethod
    def strip_required_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("company", mode="before")
    @classmethod
    def normalize_company(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or "Не указано"
        return value

    @field_validator(
        "salary_range", "schedule_graph", "working_conditions", "link", mode="before"
    )
    @classmethod
    def strip_optional_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("link")
    @classmethod
    def validate_link(cls, value: str) -> str:
        if value:
            parsed = urlsplit(value)
            if parsed.scheme not in {"https", "http"} or not parsed.hostname:
                raise ValueError("Укажите корректную ссылку с http:// или https://.")
        return value
