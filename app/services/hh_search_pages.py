import os
from urllib.parse import urlencode, urljoin

from .hh_http import (
    DEFAULT_HOST,
    HHSourceError,
    _is_hh_host,
    _request,
    canonical_vacancy_url,
)
from .hh_parsers import _SearchResultsParser

MAX_SEARCH_RESULTS = 15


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
    limit: int,
    page: int = 0,
    employer_id: str | None = None,
) -> list[dict[str, str]]:
    host = os.getenv("HH_HOST", DEFAULT_HOST).strip().lower()
    if not _is_hh_host(host):
        raise HHSourceError("HH_HOST должен быть доменом hh.ru.")
    parameters = {
        "text": position,
        "area": area_id,
        "items_on_page": max(limit * 2, 20),
        "page": page,
        "only_with_salary": "true",
    }
    if employer_id:
        parameters["employer_id"] = employer_id
    url = f"https://{host}/search/vacancy?{urlencode(parameters)}"
    parser = _SearchResultsParser()
    parser.feed(_request(url, "text/html").decode("utf-8", "replace"))
    return _canonical_results(parser.items, host, position, limit)


def _canonical_results(
    items: list[dict[str, str]], host: str, position: str, limit: int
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
        if len(results) >= limit:
            break
    return results


def _search_candidates(
    position: str,
    area_id: str,
    limit: int,
    employer_id: str | None = None,
) -> list[dict[str, str]]:
    candidate_limit = limit if employer_id else min(limit * 2, MAX_SEARCH_RESULTS * 2)
    candidates: list[dict[str, str]] = []
    seen: set[str] = set()
    for page in range(3):
        remaining = candidate_limit - len(candidates)
        if remaining <= 0:
            break
        results = _search_page(position, area_id, remaining, page, employer_id)
        for item in results:
            if item["id_vacancy"] not in seen:
                seen.add(item["id_vacancy"])
                candidates.append(item)
                if len(candidates) >= candidate_limit:
                    break
        if not results:
            break
    return candidates


def city_matches(actual: str, requested: str) -> bool:
    actual_city = " ".join(actual.casefold().split())
    requested_city = " ".join(requested.casefold().split())
    return actual_city == requested_city or actual_city.startswith(f"{requested_city},")
