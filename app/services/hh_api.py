import json
from datetime import date
from urllib.parse import urlencode

from .hh_api_record import _record_from_api_item
from .hh_dates import hh_date_parameters
from .hh_http import HHSourceError, _request, _vacancy_api_url


def _api_vacancy(vacancy_id: str) -> dict:
    body = _request(_vacancy_api_url(vacancy_id), "application/json")
    item = _decode_json(body)
    if not isinstance(item, dict):
        raise HHSourceError("HH API вернул ответ неожиданного формата.")
    return _record_from_api_item(item)


def _search_api(
    position: str,
    area_id: str,
    date_from: date | None,
    date_to: date | None,
    employer_id: str | None = None,
) -> list[dict]:
    page = 0
    pages = 1
    records = []
    while page < pages:
        parameters = {
            "text": position,
            "area": area_id,
            "per_page": 100,
            "page": page,
            **hh_date_parameters(date_from, date_to),
        }
        if employer_id:
            parameters["employer_id"] = employer_id
        url = f"https://api.hh.ru/vacancies?{urlencode(parameters)}"
        response = _decode_json(_request(url, "application/json"))
        if (
            not isinstance(response, dict)
            or not isinstance(response.get("items"), list)
            or not isinstance(response.get("pages"), int)
        ):
            raise HHSourceError("HH API вернул список вакансий в неожиданном формате.")
        pages = response["pages"]
        records.extend(
            _record_from_api_item(item)
            for item in response["items"]
            if isinstance(item, dict)
        )
        if not response["items"]:
            break
        page += 1
    return records


def _decode_json(body: bytes) -> object:
    try:
        return json.loads(body)
    except json.JSONDecodeError as error:
        raise HHSourceError("HH API вернул некорректный JSON.") from error
