from datetime import date
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

from .hh_api import _search_api
from .hh_fetch import _fetch_public_vacancy_page, fetch_hh_vacancy
from .hh_http import (
    DEFAULT_AREA_ID,
    HHSourceError,
    _api_is_configured,
    canonical_vacancy_url,
)
from .hh_search_pages import _search_candidates, city_matches
from .hh_search_pages import position_matches


def search_hh_vacancies(
    position: str,
    city: str,
    date_from: date | None = None,
    date_to: date | None = None,
    employer_id: str | None = None,
) -> tuple[list[dict], str, list[str]]:
    _validate_search(position, city, date_from, date_to)
    area_id = _area_id(city)
    api_notice = "HH_USER_AGENT не задан; поиск выполнен по открытой странице HH."
    if _api_is_configured():
        try:
            records = _search_api(
                position.strip(), area_id, date_from, date_to, employer_id
            )
            selected, warnings = _filter_records(
                records, position, city, date_from, date_to
            )
            selected, schedule_warnings = _enrich_missing_schedules(selected)
            warnings.extend(schedule_warnings)
            return selected, "official_api", warnings
        except HHSourceError as error:
            if error.status_code == 429:
                raise
            if error.status_code not in {400, 403}:
                raise
            if error.status_code == 403:
                api_notice = (
                    f"{error} Проверьте формат HH_USER_AGENT и доступность "
                    "HH API. Поиск продолжен по открытым страницам HH."
                )
            else:
                api_notice = (
                    "HH API вернул HTTP 400; "
                    "выполнен поиск по открытым страницам HH."
                )
    candidates = _search_candidates(
        position.strip(), area_id, date_from, date_to, employer_id
    )
    records, warnings = _fetch_search_results(
        candidates, position, city, date_from, date_to
    )
    return records, api_notice, warnings


def _validate_search(
    position: str,
    city: str,
    date_from: date | None,
    date_to: date | None,
) -> None:
    if not position.strip() or not city.strip():
        raise HHSourceError("Укажите должность и город для поиска HH.")
    if date_from and date_to and date_from > date_to:
        raise HHSourceError("Дата «с» не может быть позже даты «по».", 422)


def _area_id(city: str) -> str:
    configured = os.getenv("HH_AREA_ID", "").strip()
    if configured:
        return configured
    if city.strip().casefold() == "волгоград":
        return DEFAULT_AREA_ID
    raise HHSourceError(
        "Для этого города не настроен HH area ID. "
        "Укажите HH_AREA_ID или импортируйте вакансию по ссылке."
    )


def _filter_records(
    records: list[dict],
    position: str,
    city: str,
    date_from: date | None,
    date_to: date | None,
) -> tuple[list[dict], list[str]]:
    selected = []
    warnings = []
    for row in records:
        if not (
            position_matches(row["position"], position)
            and city_matches(row["city"], city)
        ):
            continue
        matches_date, missing_date = _matches_date_range(row, date_from, date_to)
        if matches_date:
            selected.append(row)
        elif missing_date:
            warnings.append(
                f"{row['id_vacancy']}: дата публикации не указана; "
                "вакансия не включена в выбранный период."
            )
    return selected, warnings


def _matches_date_range(
    row: dict, date_from: date | None, date_to: date | None
) -> tuple[bool, bool]:
    if date_from is None and date_to is None:
        return True, False
    publication_date = row.get("publication_date")
    if not publication_date:
        return False, True
    try:
        published = date.fromisoformat(publication_date)
    except ValueError:
        return False, True
    return (
        (date_from is None or published >= date_from)
        and (date_to is None or published <= date_to),
        False,
    )


def _fetch_search_results(
    candidates: list[dict[str, str]],
    position: str,
    city: str,
    date_from: date | None,
    date_to: date | None,
) -> tuple[list[dict], list[str]]:
    records: dict[str, dict] = {}
    warnings: list[str] = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        tasks = _submit_candidate_pages(executor, candidates)
        for future in as_completed(tasks):
            vacancy_id = tasks[future]
            try:
                record = future.result()
            except HHSourceError as error:
                if error.status_code == 429:
                    raise
                warnings.append(f"{vacancy_id}: {error}")
                continue
            if not (
                position_matches(record["position"], position)
                and city_matches(record["city"], city)
            ):
                continue
            matches_date, missing_date = _matches_date_range(
                record, date_from, date_to
            )
            if matches_date:
                records[vacancy_id] = record
            elif missing_date:
                warnings.append(
                    f"{vacancy_id}: дата публикации не указана; "
                    "вакансия не включена в выбранный период."
                )
    ordered = [records[item["id_vacancy"]] for item in candidates if item["id_vacancy"] in records]
    return ordered, warnings


def _enrich_missing_schedules(records: list[dict]) -> tuple[list[dict], list[str]]:
    missing = [record for record in records if not record.get("schedule_graph")]
    if not missing:
        return records, []

    warnings = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        tasks = {
            executor.submit(fetch_hh_vacancy, record["link"]): record
            for record in missing
        }
        for future in as_completed(tasks):
            record = tasks[future]
            try:
                details, _ = future.result()
            except HHSourceError as error:
                if error.status_code == 429:
                    raise
                warnings.append(
                    f"{record['id_vacancy']}: не удалось загрузить график "
                    f"из объявления: {error}"
                )
                continue
            schedule = details.get("schedule_graph")
            if isinstance(schedule, str) and schedule.strip():
                record["schedule_graph"] = schedule.strip()
            else:
                warnings.append(
                    f"{record['id_vacancy']}: график не удалось извлечь "
                    "автоматически."
                )
    return records, warnings


def _submit_candidate_pages(executor, candidates: list[dict[str, str]]) -> dict:
    tasks = {}
    for item in candidates:
        _, vacancy_id, host = canonical_vacancy_url(item["url"])
        future = executor.submit(_fetch_public_vacancy_page, item["url"], host, vacancy_id)
        tasks[future] = vacancy_id
    return tasks
