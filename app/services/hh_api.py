import json
from urllib.parse import urlencode

from .hh_api_record import _record_from_api_item
from .hh_http import HHSourceError, _request, _vacancy_api_url


def _api_vacancy(vacancy_id: str) -> dict:
    body = _request(_vacancy_api_url(vacancy_id), "application/json")
    item = _decode_json(body)
    if not isinstance(item, dict):
        raise HHSourceError("HH API вернул ответ неожиданного формата.")
    return _record_from_api_item(item)


def _search_api(
    position: str, area_id: str, limit: int, employer_id: str | None = None
) -> list[dict]:
    parameters = {
        "text": position,
        "area": area_id,
        "per_page": limit,
        "page": 0,
        "only_with_salary": "true",
    }
    if employer_id:
        parameters["employer_id"] = employer_id
    url = f"https://api.hh.ru/vacancies?{urlencode(parameters)}"
    response = _decode_json(_request(url, "application/json"))
    if not isinstance(response, dict) or not isinstance(response.get("items"), list):
        raise HHSourceError("HH API вернул список вакансий в неожиданном формате.")
    return [
        _record_from_api_item(item)
        for item in response["items"]
        if isinstance(item, dict)
    ]


def _decode_json(body: bytes) -> object:
    try:
        return json.loads(body)
    except json.JSONDecodeError as error:
        raise HHSourceError("HH API вернул некорректный JSON.") from error
