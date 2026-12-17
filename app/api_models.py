from typing import Literal

from pydantic import BaseModel, Field

from app.models.vacancy import VacancyCreate


class ImportRequest(BaseModel):
    vacancies: list[VacancyCreate] = Field(min_length=1)


class HHLinkRequest(BaseModel):
    url: str = Field(min_length=1)


class HHSearchRequest(BaseModel):
    position: str = Field(min_length=1)
    city: str = Field(min_length=1)
    limit: int = Field(default=15, ge=1, le=15)


class DecisionRequest(BaseModel):
    status: Literal["accepted", "rejected"]


class DraftRequest(BaseModel):
    position: str
    city: str
    text: str
    decision: Literal["pending", "accepted", "rejected"]
