import json
import os
import re
import time
from datetime import date
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app.services.hh_search_pages import position_matches

MAX_RESPONSE_BYTES = 5_000_000
REQUEST_TIMEOUT_SECONDS = 15
UPSTREAM_RETRIES = 1
RETRYABLE_HTTP_STATUSES = {502, 503, 504}
RETRYABLE_API_STATUSES = {str(code) for code in RETRYABLE_HTTP_STATUSES}
PAGE_LIMIT = 100
MAX_PAGES = 100
ALLOWED_HOSTS = {"opendata.trudvsem.ru", "trudvsem.ru", "www.trudvsem.ru"}


class TrudvsemSourceError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class _TrudvsemRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        parsed = urlsplit(new_url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
            raise URLError("Trudvsem redirected outside allowed domains")
        return super().redirect_request(request, response, code, message, headers, new_url)


def _validate_search(
    position: str,
    city: str,
    date_from: date | None,
    date_to: date | None,
) -> None:
    if not position.strip() or not city.strip():
        raise TrudvsemSourceError("Укажите должность и город для поиска Работа в России.")
    if date_from and date_to and date_from > date_to:
        raise TrudvsemSourceError(
            "Дата «с» не может быть позже даты «по».", status_code=422
        )


def _request_page(parameters: dict) -> dict:
    host = os.getenv("TRUDVSEM_HOST", "opendata.trudvsem.ru").strip().lower()
    if host not in {"opendata.trudvsem.ru", "trudvsem.ru", "www.trudvsem.ru"}:
        raise TrudvsemSourceError("TRUDVSEM_HOST должен быть официальным доменом trudvsem.ru.")
    url = f"https://{host}/api/v1/vacancies?{urlencode(parameters)}"
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "HoReCaSalaryMonitor/1.0",
        },
    )
    for attempt in range(UPSTREAM_RETRIES + 1):
        try:
            with build_opener(_TrudvsemRedirectHandler()).open(
                request, timeout=REQUEST_TIMEOUT_SECONDS
            ) as response:
                final_host = (urlsplit(response.geturl()).hostname or "").lower()
                if final_host not in ALLOWED_HOSTS:
                    raise TrudvsemSourceError(
                        "Работа в России перенаправила запрос за пределы официального домена."
                    )
                body = response.read(MAX_RESPONSE_BYTES + 1)
                if len(body) > MAX_RESPONSE_BYTES:
                    raise TrudvsemSourceError(
                        "Ответ Работа в России превышает допустимый размер."
                    )
            payload = json.loads(body.decode("utf-8", "replace"))
            if not isinstance(payload, dict):
                raise TrudvsemSourceError(
                    "Неожиданная структура ответа Работа в России."
                )
            status = payload.get("status")
            if status is not None and str(status) != "200":
                meta = payload.get("meta")
                detail = meta.get("error") if isinstance(meta, dict) else None
                if (
                    str(status) in RETRYABLE_API_STATUSES
                    and attempt < UPSTREAM_RETRIES
                ):
                    time.sleep(0.5)
                    continue
                raise TrudvsemSourceError(
                    f"Работа в России вернула ошибку API {status}"
                    + (f": {detail}" if detail else "."),
                    status_code=int(status)
                    if str(status).isdigit()
                    and int(status) in RETRYABLE_HTTP_STATUSES
                    else None,
                )
            return payload
        except HTTPError as error:
            error.close()
            if (
                error.code in RETRYABLE_HTTP_STATUSES
                and attempt < UPSTREAM_RETRIES
            ):
                time.sleep(0.5)
                continue
            raise TrudvsemSourceError(
                f"Работа в России вернула HTTP {error.code}.",
                status_code=error.code,
            ) from error
        except URLError as error:
            raise TrudvsemSourceError(
                f"Не удалось подключиться к Работа в России: {error.reason}"
            ) from error
        except TimeoutError as error:
            raise TrudvsemSourceError(
                "Истекло время ожидания ответа Работа в России."
            ) from error
        except json.JSONDecodeError as error:
            raise TrudvsemSourceError(
                "Работа в России вернула невалидный JSON."
            ) from error


def _extract_rows(payload: dict) -> list:
    candidates = (
        payload.get("vacancies"),
        payload.get("results", {}).get("vacancies")
        if isinstance(payload.get("results"), dict)
        else payload.get("results"),
        payload.get("data"),
    )
    for candidate in candidates:
        if isinstance(candidate, list):
            return candidate
    return []


def _unwrap(row):
    if not isinstance(row, dict):
        return None
    nested = row.get("vacancy")
    return nested if isinstance(nested, dict) else row


def _first(record: dict, *paths):
    for path in paths:
        value = record
        for key in path:
            if not isinstance(value, dict):
                value = None
                break
            value = value.get(key)
        if value not in (None, "", []):
            return value
    return None


def _text(value) -> str:
    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, (int, float)):
        return str(value)
    return ""


def _find_remote_id(record: dict) -> str:
    value = _first(
        record,
        ("id",),
        ("vacancyId",),
        ("vacancy_id",),
        ("uuid",),
        ("id_vacancy",),
    )
    return _text(value)


def _find_title(record: dict) -> str:
    value = _first(
        record,
        ("job-name",),
        ("typicalPosition",),
        ("vacancyName",),
        ("vacancy_name",),
        ("name",),
        ("position",),
        ("title",),
    )
    return _text(value)


def _find_company(record: dict) -> str:
    value = _first(
        record,
        ("company", "name"),
        ("company",),
        ("companyName",),
        ("employer", "name"),
        ("employerName",),
        ("organization", "name"),
    )
    return _text(value) or "Не указано"


def _find_city(record: dict, requested_city: str) -> str:
    addresses = record.get("addresses")
    if isinstance(addresses, dict):
        addresses = addresses.get("address", addresses)
    if isinstance(addresses, dict):
        addresses = [addresses]
    if isinstance(addresses, list):
        for address in addresses:
            if isinstance(address, dict):
                city = _first(
                    address,
                    ("addressCity",),
                    ("city",),
                    ("settlement",),
                    ("location",),
                )
                if city:
                    candidate = _text(city)
                    parts = [part.strip() for part in candidate.split(",")]
                    requested = requested_city.strip().casefold()
                    for part in parts:
                        normalized = re.sub(
                            r"^(?:г\.?|город)\s*", "", part, flags=re.IGNORECASE
                        )
                        if requested in normalized.casefold():
                            return normalized
                    if len(parts) == 1:
                        return candidate
                    return candidate
    value = _first(
        record,
        ("address", "addressCity"),
        ("address", "city"),
        ("city",),
    )
    return _text(value) or "Не указано"


def _find_salary(record: dict) -> str:
    salary = record.get("salary")
    if isinstance(salary, dict):
        low = _text(_first(salary, ("from",), ("min",), ("minimum",), ("salaryMin",)))
        high = _text(_first(salary, ("to",), ("max",), ("maximum",), ("salaryMax",)))
        currency = _text(_first(salary, ("currency",), ("currencyName",))) or "руб."
        if low and high:
            return f"{low}–{high} {currency}/мес."
        if low:
            return f"от {low} {currency}/мес."
        if high:
            return f"до {high} {currency}/мес."
    value = _text(_first(record, ("salaryRange",), ("salary",)))
    if value:
        return value
    low = _text(_first(record, ("salary_min",), ("salaryMin",), ("salaryFrom",)))
    high = _text(_first(record, ("salary_max",), ("salaryMax",), ("salaryTo",)))
    currency = _text(_first(record, ("currency",))) or "руб."
    if low and high:
        return f"{low}–{high} {currency}/мес."
    if low:
        return f"от {low} {currency}/мес."
    if high:
        return f"до {high} {currency}/мес."
    return ""


def _find_publication_date(record: dict) -> date | None:
    value = _first(
        record,
        ("creation-date",),
        ("publicationDate",),
        ("creationDate",),
        ("creation_date",),
        ("dateCreation",),
        ("date",),
    )
    text = _text(value)
    if not text:
        return None
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", text)
    if not match:
        return None
    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def _find_link(record: dict, remote_id: str) -> str:
    value = _first(
        record,
        ("vac_url",),
        ("vacancyUrl",),
        ("vacancy_url",),
        ("url",),
        ("link",),
    )
    link = _text(value)
    if link:
        parsed = urlsplit(link)
        if parsed.scheme in {"http", "https"} and parsed.hostname:
            hostname = parsed.hostname.lower()
            if hostname in ALLOWED_HOSTS or hostname.endswith(".trudvsem.ru"):
                return link
    if remote_id:
        return f"https://trudvsem.ru/vacancy/card/{remote_id}"
    return ""


def _find_schedule(record: dict) -> str:
    value = _first(
        record,
        ("schedule",),
        ("scheduleType",),
        ("workSchedule",),
        ("workingHours",),
    )
    if isinstance(value, dict):
        value = _first(value, ("name",), ("title",), ("code",))
    return _text(value)


def _find_conditions(record: dict) -> str:
    values = []
    for path in (
        ("duty",),
        ("requirement",),
        ("workingConditions",),
        ("conditions",),
        ("socialProtection",),
        ("socialPackage",),
        ("accommodation",),
        ("housing",),
    ):
        value = _first(record, path)
        if isinstance(value, dict):
            value = _first(value, ("name",), ("title",), ("description",))
        text = _text(value)
        if text:
            values.append(text)
    return "; ".join(dict.fromkeys(values))


def map_trudvsem_record(
    row, requested_city: str = ""
) -> tuple[dict | None, str | None]:
    record = _unwrap(row)
    if record is None:
        return None, "Получена пустая или не распознанная запись."
    remote_id = _find_remote_id(record)
    position = _find_title(record)
    city = _find_city(record, requested_city)
    if not remote_id:
        return None, "Запись пропущена: не указан ID вакансии."
    if not position:
        return None, f"trudvsem:{remote_id}: не указана должность."
    return {
        "id_vacancy": f"trudvsem:{remote_id}",
        "source": "trudvsem.ru",
        "company": _find_company(record),
        "position": position,
        "city": city,
        "salary_range": _find_salary(record),
        "contract_type": "unknown",
        "schedule_graph": _find_schedule(record),
        "working_conditions": _find_conditions(record),
        "link": _find_link(record, remote_id),
        "fixation_date": date.today().isoformat(),
        "publication_date": (
            _find_publication_date(record).isoformat()
            if _find_publication_date(record)
            else None
        ),
    }, None


def search_trudvsem_vacancies(
    position: str,
    city: str,
    date_from: date | None = None,
    date_to: date | None = None,
) -> tuple[list[dict], str, list[str]]:
    _validate_search(position, city, date_from, date_to)
    parameters = {
        "text": position.strip(),
        "limit": PAGE_LIMIT,
        "offset": 0,
    }
    records = []
    warnings = []
    seen = set()
    for page in range(MAX_PAGES):
        parameters["offset"] = page
        payload = _request_page(parameters.copy())
        rows = _extract_rows(payload)
        if not rows:
            break
        for row in rows:
            mapped, warning = map_trudvsem_record(row, city)
            if warning:
                warnings.append(warning)
                continue
            if not position_matches(mapped["position"], position):
                continue
            actual_city = mapped["city"].casefold()
            requested_city = city.strip().casefold()
            if actual_city == "не указано":
                warnings.append(
                    f"{mapped['id_vacancy']}: адрес не содержит города; "
                    "вакансия не включена в поиск по городу."
                )
                continue
            if requested_city not in actual_city:
                continue
            published = mapped["publication_date"]
            if date_from or date_to:
                if not published:
                    warnings.append(
                        f"{mapped['id_vacancy']}: дата публикации не указана; "
                        "запись не включена в выбранный период."
                    )
                    continue
                try:
                    published_date = date.fromisoformat(published)
                except ValueError:
                    warnings.append(
                        f"{mapped['id_vacancy']}: дата публикации не распознана."
                    )
                    continue
                if date_from and published_date < date_from:
                    continue
                if date_to and published_date > date_to:
                    continue
            if mapped["id_vacancy"] not in seen:
                seen.add(mapped["id_vacancy"])
                records.append(mapped)
        if len(rows) < PAGE_LIMIT:
            break
        meta = payload.get("meta")
        total = meta.get("total") if isinstance(meta, dict) else None
        try:
            total_count = int(total)
        except (TypeError, ValueError):
            total_count = None
        if total_count is not None and (page + 1) * PAGE_LIMIT >= total_count:
            break
        if page == MAX_PAGES - 1:
            warnings.append(
                "Достигнут лимит API в 10 000 записей; возможны дополнительные вакансии."
            )
    return records, "official_api", warnings
