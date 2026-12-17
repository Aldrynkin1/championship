from .hh_api import _api_vacancy
from .hh_html_record import _record_from_html_page
from .hh_http import (
    HHSourceError,
    _api_is_configured,
    _request,
    canonical_vacancy_url,
)


def fetch_hh_vacancy(url: str) -> tuple[dict, str]:
    canonical, vacancy_id, host = canonical_vacancy_url(url)
    api_notice = "HH_USER_AGENT не задан; использована открытая страница вакансии."
    if _api_is_configured():
        try:
            return _api_vacancy(vacancy_id), "official_api"
        except HHSourceError as error:
            if error.status_code == 429:
                raise
            if error.status_code not in {400, 403}:
                raise
            api_notice = (
                f"HH API вернул HTTP {error.status_code}; "
                "использована открытая страница вакансии."
            )
    record = _fetch_public_vacancy_page(canonical, host, vacancy_id)
    return record, api_notice


def _fetch_public_vacancy_page(canonical: str, host: str, vacancy_id: str) -> dict:
    url = f"https://{host}/vacancy/{vacancy_id}"
    html = _request(url, "text/html").decode("utf-8", "replace")
    record = _record_from_html_page(html, canonical, vacancy_id)
    if not record["city"]:
        raise HHSourceError("HH не указал город в структурированных данных вакансии.")
    return record
