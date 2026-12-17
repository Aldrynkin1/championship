import os
from concurrent.futures import ThreadPoolExecutor, as_completed

from .hh_api import _search_api
from .hh_fetch import _fetch_public_vacancy_page
from .hh_http import (
    DEFAULT_AREA_ID,
    HHSourceError,
    _api_is_configured,
    canonical_vacancy_url,
)
from .hh_search_pages import MAX_SEARCH_RESULTS, _search_candidates, city_matches
from .hh_search_pages import position_matches


def search_hh_vacancies(
    position: str,
    city: str,
    limit: int = 15,
    employer_id: str | None = None,
) -> tuple[list[dict], str, list[str]]:
    _validate_search(position, city, limit)
    area_id = _area_id(city)
    api_notice = "HH_USER_AGENT не задан; поиск выполнен по открытой странице HH."
    if _api_is_configured():
        try:
            records = _search_api(position.strip(), area_id, limit, employer_id)
            selected = _filter_records(records, position, city)
            return selected, "official_api", []
        except HHSourceError as error:
            if error.status_code == 429:
                raise
            if error.status_code not in {400, 403}:
                raise
            api_notice = (
                f"HH API вернул HTTP {error.status_code}; "
                "выполнен поиск по открытым страницам HH."
            )
    candidates = _search_candidates(position.strip(), area_id, limit, employer_id)
    records, warnings = _fetch_search_results(candidates, position, city)
    return records[:limit], api_notice, warnings


def _validate_search(position: str, city: str, limit: int) -> None:
    if not 1 <= limit <= MAX_SEARCH_RESULTS:
        raise HHSourceError(f"Лимит поиска должен быть от 1 до {MAX_SEARCH_RESULTS}.")
    if not position.strip() or not city.strip():
        raise HHSourceError("Укажите должность и город для поиска HH.")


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


def _filter_records(records: list[dict], position: str, city: str) -> list[dict]:
    return [
        row for row in records
        if position_matches(row["position"], position) and city_matches(row["city"], city)
    ]


def _fetch_search_results(
    candidates: list[dict[str, str]], position: str, city: str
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
            if position_matches(record["position"], position) and city_matches(record["city"], city):
                records[vacancy_id] = record
    ordered = [records[item["id_vacancy"]] for item in candidates if item["id_vacancy"] in records]
    return ordered, warnings


def _submit_candidate_pages(executor, candidates: list[dict[str, str]]) -> dict:
    tasks = {}
    for item in candidates:
        _, vacancy_id, host = canonical_vacancy_url(item["url"])
        future = executor.submit(_fetch_public_vacancy_page, item["url"], host, vacancy_id)
        tasks[future] = vacancy_id
    return tasks
