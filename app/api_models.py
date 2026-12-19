from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.date_ranges import date_range_error
from app.models.vacancy import VacancyCreate


class ImportRequest(BaseModel):
    vacancies: list[VacancyCreate] = Field(min_length=1)


class HHLinkRequest(BaseModel):
    url: str = Field(min_length=1)


class HHSearchRequest(BaseModel):
    position: str = Field(min_length=1)
    city: str = Field(min_length=1)
    date_from: date | None = None
    date_to: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self):
        error = date_range_error(self.date_from, self.date_to)
        if error:
            raise ValueError(error)
        return self


class TrudvsemSearchRequest(BaseModel):
    position: str = Field(min_length=1)
    city: str = Field(min_length=1)
    date_from: date | None = None
    date_to: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self):
        error = date_range_error(self.date_from, self.date_to)
        if error:
            raise ValueError(error)
        return self


class DecisionRequest(BaseModel):
    status: Literal["accepted", "rejected"]


class DraftRequest(BaseModel):
    position: str
    city: str
    date_from: date | None = None
    date_to: date | None = None
    text: str
    decision: Literal["pending", "accepted", "rejected"]

    @model_validator(mode="after")
    def validate_date_range(self):
        error = date_range_error(self.date_from, self.date_to)
        if error:
            raise ValueError(error)
        return self
