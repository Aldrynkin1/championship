from datetime import date
import os
from urllib.parse import urlencode, urljoin

from .hh_dates import hh_date_parameters
from .hh_http import (
    DEFAULT_HOST,
    HHSourceError,
    _is_hh_host,
    _request,
    canonical_vacancy_url,
)
from .hh_parsers import _SearchResultsParser

HH_PAGE_SIZE = 100
MAX_SEARCH_RESPONSE_BYTES = 5_000_000


def position_matches(actual: str, requested: str) -> bool:
    actual_title = " ".join(actual.casefold().split())
    requested_title = " ".join(requested.casefold().split())
    if actual_title == requested_title:
        return True
    suffix = actual_title[len(requested_title) :] if actual_title.startswith(requested_title) else ""
    return suffix.startswith((" (", " —", " –", " -", ","))


def _search_page(
    position: str,
    area_id: str,
    page: int = 0,
    date_from: date | None = None,
    date_to: date | None = None,
    employer_id: str | None = None,
) -> list[dict[str, str]]:
    host = os.getenv("HH_HOST", DEFAULT_HOST).strip().lower()
    if not _is_hh_host(host):
        raise HHSourceError("HH_HOST должен быть доменом hh.ru.")
    parameters = {
        "text": position,
        "area": area_id,
        "items_on_page": HH_PAGE_SIZE,
        "page": page,
        **hh_date_parameters(date_from, date_to),
    }
    if employer_id:
        parameters["employer_id"] = employer_id
    url = f"https://{host}/search/vacancy?{urlencode(parameters)}"
    parser = _SearchResultsParser()
    parser.feed(
        _request(
            url,
            "text/html",
            max_response_bytes=MAX_SEARCH_RESPONSE_BYTES,
        ).decode("utf-8", "replace")
    )
    return _canonical_results(parser.items, host, position)


def _canonical_results(
    items: list[dict[str, str]], host: str, position: str
) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in items:
        if not position_matches(item["title"], position):
            continue
        url = urljoin(f"https://{host}/", item["href"])
        try:
            canonical, vacancy_id, _ = canonical_vacancy_url(url)
        except HHSourceError:
            continue
        if vacancy_id not in seen:
            seen.add(vacancy_id)
            results.append({"id_vacancy": vacancy_id, "url": canonical})
    return results


def _search_candidates(
    position: str,
    area_id: str,
    date_from: date | None = None,
    date_to: date | None = None,
    employer_id: str | None = None,
) -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    seen: set[str] = set()
    page = 0
    while True:
        results = _search_page(
            position, area_id, page, date_from, date_to, employer_id
        )
        new_results = [item for item in results if item["id_vacancy"] not in seen]
        if not new_results:
            break
        for item in new_results:
            seen.add(item["id_vacancy"])
            candidates.append(item)
        page += 1
    return candidates


def city_matches(actual: str, requested: str) -> bool:
    actual_city = " ".join(actual.casefold().split())
    requested_city = " ".join(requested.casefold().split())
    return actual_city == requested_city or actual_city.startswith(f"{requested_city},")
