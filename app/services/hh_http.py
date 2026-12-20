import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_RESPONSE_BYTES = 2_000_000
MAX_ERROR_DETAIL_BYTES = 4_096
REQUEST_TIMEOUT_SECONDS = 12
DEFAULT_HOST = "volgograd.hh.ru"
DEFAULT_AREA_ID = "24"
HH_HOST_PATTERN = re.compile(r"^(?:[a-z0-9-]+\.)*hh\.ru$")
VACANCY_PATH_PATTERN = re.compile(r"^/vacancy/(\d+)/?$")


class HHSourceError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def _http_error_detail(error: HTTPError) -> str | None:
    try:
        payload = json.loads(error.read(MAX_ERROR_DETAIL_BYTES))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None

    errors = payload.get("errors")
    if isinstance(errors, list):
        descriptions = [
            item.get("description")
            for item in errors
            if isinstance(item, dict) and isinstance(item.get("description"), str)
        ]
        detail = " · ".join(descriptions)
    else:
        detail = payload.get("description") or payload.get("message")
    if not isinstance(detail, str):
        return None
    detail = " ".join(detail.split())
    return detail[:300] or None


def _is_hh_host(host: str | None) -> bool:
    return bool(host and HH_HOST_PATTERN.fullmatch(host.lower()))


class _HHRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        parsed = urlsplit(new_url)
        host = parsed.hostname
        try:
            port = parsed.port
        except ValueError:
            port = -1
        if (
            host is None
            or not _is_hh_host(host)
            or parsed.username
            or parsed.password
            or (parsed.scheme == "https" and port not in (None, 443))
            or (parsed.scheme == "http" and port not in (None, 80))
            or parsed.scheme not in {"http", "https"}
        ):
            target_host = host or "неизвестный"
            raise URLError(
                f"HH перенаправил запрос на небезопасный адрес: {target_host}"
            )
        secure_url = urlunsplit(
            ("https", host, parsed.path, parsed.query, parsed.fragment)
        )
        return super().redirect_request(
            request, response, code, message, headers, secure_url
        )


def _request(
    url: str, accept: str, max_response_bytes: int = MAX_RESPONSE_BYTES
) -> bytes:
    user_agent = os.getenv("HH_USER_AGENT", "HoReCaSalaryMonitor/0.1 (local prototype)")
    request = Request(url, headers={"Accept": accept, "User-Agent": user_agent})
    try:
        with build_opener(_HHRedirectHandler()).open(
            request, timeout=REQUEST_TIMEOUT_SECONDS
        ) as response:
            if not _is_hh_host(urlsplit(response.geturl()).hostname):
                raise HHSourceError("HH перенаправил запрос за пределы домена hh.ru.")
            body = response.read(max_response_bytes + 1)
            if len(body) > max_response_bytes:
                raise HHSourceError("Ответ HH превышает допустимый размер.")
            return body
    except HTTPError as error:
        detail = _http_error_detail(error)
        error.close()
        if error.code == 429:
            raise HHSourceError(
                "HH ограничил частоту запросов (HTTP 429). Подождите и повторите позже.",
                status_code=429,
            ) from error
        message = f"HH вернул HTTP {error.code}"
        if detail:
            message += f": {detail}"
        raise HHSourceError(f"{message}.", status_code=error.code) from error
    except URLError as error:
        raise HHSourceError(f"Не удалось подключиться к HH: {error.reason}") from error
    except TimeoutError as error:
        raise HHSourceError("Истекло время ожидания ответа HH.") from error


def _api_is_configured() -> bool:
    return bool(os.getenv("HH_USER_AGENT", "").strip())


def _vacancy_api_url(vacancy_id: str) -> str:
    return f"https://api.hh.ru/vacancies/{vacancy_id}"


def canonical_vacancy_url(url: str) -> tuple[str, str, str]:
    try:
        parsed = urlsplit(url.strip())
        port = parsed.port
    except ValueError as error:
        raise HHSourceError("Некорректная ссылка HH.", status_code=422) from error
    host = parsed.hostname.lower() if parsed.hostname else None
    match = VACANCY_PATH_PATTERN.fullmatch(parsed.path)
    if (
        parsed.scheme != "https"
        or not _is_hh_host(host)
        or port not in (None, 443)
        or parsed.username
        or parsed.password
        or not match
    ):
        raise HHSourceError(
            "Укажите ссылку вида https://*.hh.ru/vacancy/123456.",
            status_code=422,
        )
    vacancy_id = match.group(1)
    canonical = urlunsplit(("https", host, f"/vacancy/{vacancy_id}", "", ""))
    return canonical, vacancy_id, host
