import json

from app.config import DEMO_FILE, SNAPSHOT_FILE
from app.models.vacancy import VacancyCreate
from app.services.hh import position_matches
from app.services.salary import normalize_salary

vacancies: dict[str, dict] = {}
drafts: dict[tuple[str, str], dict[str, str]] = {}


class DuplicateVacancyError(ValueError):
    pass


def import_vacancy_records(items: list[VacancyCreate]) -> int:
    incoming_ids = [item.id_vacancy for item in items]
    if len(incoming_ids) != len(set(incoming_ids)):
        raise DuplicateVacancyError("В импорте есть повторяющиеся ID вакансий.")
    duplicates = set(incoming_ids).intersection(vacancies)
    if duplicates:
        duplicate_id = sorted(duplicates)[0]
        raise DuplicateVacancyError(f"ID вакансии уже существует: {duplicate_id}")
    for item in items:
        record = prepare_vacancy(item)
        vacancies[record["id_vacancy"]] = record
    return len(items)


def prepare_vacancy(item: VacancyCreate) -> dict:
    record = item.model_dump(mode="json")
    normalized = normalize_salary(item.salary_range, item.contract_type)
    record.update(normalized)
    missing_link = item.source != "synthetic" and not item.link
    record["review_status"] = (
        "requires_review"
        if normalized["salary_status"] != "accepted" or missing_link
        else "accepted"
    )
    record["review_note"] = "Не указана ссылка на исходное объявление." if missing_link else ""
    return record


def load_demo() -> int:
    added = 0
    for item in _read_records(DEMO_FILE):
        record = prepare_vacancy(VacancyCreate.model_validate(item))
        if record["id_vacancy"] not in vacancies:
            added += 1
        vacancies.setdefault(record["id_vacancy"], record)
    return added


def load_initial() -> None:
    vacancies.clear()
    drafts.clear()
    for item in _read_records(SNAPSHOT_FILE):
        record = prepare_vacancy(VacancyCreate.model_validate(item))
        vacancies[record["id_vacancy"]] = record


def _read_records(path) -> list[dict]:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def selected_vacancies(position: str, city: str) -> list[dict]:
    normalized_city = city.strip().casefold()
    return [
        item
        for item in vacancies.values()
        if position_matches(item["position"], position)
        and item["city"].strip().casefold() == normalized_city
    ]


def record_hh_vacancy(raw_record: dict) -> tuple[dict, bool]:
    record = prepare_vacancy(VacancyCreate.model_validate(raw_record))
    existing = vacancies.get(record["id_vacancy"])
    if existing is not None and existing["review_status"] == "rejected":
        record["review_status"] = "rejected"
    vacancies[record["id_vacancy"]] = record
    return record, existing is not None
