from datetime import date

from fastapi import APIRouter, HTTPException, Query

from app.date_ranges import date_range_error
from app.api_models import DecisionRequest, ImportRequest
from app.store import (
    DuplicateVacancyError,
    import_vacancy_records,
    load_demo,
    selected_vacancies,
    vacancies,
)

router = APIRouter()


@router.get("/api/vacancies")
def get_vacancies(
    position: str = Query(min_length=1),
    city: str = Query(min_length=1),
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[dict]:
    error = date_range_error(date_from, date_to)
    if error:
        raise HTTPException(status_code=422, detail=error)
    return selected_vacancies(position, city, date_from, date_to)


@router.post("/api/vacancies/import")
def import_vacancies(request: ImportRequest) -> dict:
    try:
        imported = import_vacancy_records(request.vacancies)
    except DuplicateVacancyError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return {"imported": imported}


@router.post("/api/demo/load")
def reset_demo() -> dict:
    loaded = load_demo()
    return {"loaded": loaded, "notice": "Добавлены учебные синтетические записи."}


@router.patch("/api/vacancies/{vacancy_id}/decision")
def update_decision(vacancy_id: str, request: DecisionRequest) -> dict:
    record = vacancies.get(vacancy_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Вакансия не найдена")
    if request.status == "accepted" and not _can_accept(record):
        raise HTTPException(
            status_code=422,
            detail="Для принятия проверьте зарплату и добавьте ссылку на объявление.",
        )
    record["review_status"] = request.status
    return record


def _can_accept(record: dict) -> bool:
    has_salary = record["salary_status"] == "accepted"
    has_link = record["source"] == "synthetic" or bool(record["link"])
    return has_salary and has_link
