from datetime import date
from io import BytesIO
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import Request
from unittest.mock import Mock, patch

from pydantic import ValidationError

from app.api_models import HHSearchRequest
from app.services.hh_api_record import _record_from_api_item
from app.services.hh_salary import _schedule
from app.models.vacancy import VacancyCreate
from app.services.hh import (
    HHSourceError,
    canonical_vacancy_url,
    position_matches,
)
from app.services.hh_http import HHSourceError, _HHRedirectHandler, _request


class HHValidationTests(unittest.TestCase):
    def test_http_error_includes_safe_json_description(self):
        error = HTTPError(
            "https://api.hh.ru/vacancies",
            403,
            "Forbidden",
            {},
            BytesIO(b'{"errors":[{"description":"Access denied by policy"}]}'),
        )
        opener = Mock()
        opener.open.side_effect = error

        with patch("app.services.hh_http.build_opener", return_value=opener):
            with self.assertRaises(HHSourceError) as raised:
                _request("https://api.hh.ru/vacancies", "application/json")

        self.assertEqual(raised.exception.status_code, 403)
        self.assertIn("Access denied by policy", str(raised.exception))

    def test_rur_api_currency_is_rendered_as_rubles(self):
        record = _record_from_api_item(
            {
                "salary": {"from": 50_000, "currency": "RUR", "gross": False},
                "alternate_url": "https://hh.ru/vacancy/123",
                "employer": {"name": "Магазин"},
                "area": {"name": "Волгоград"},
                "name": "Кассир",
            }
        )

        self.assertIn("₽", record["salary_range"])

    def test_api_record_extracts_shift_and_hours_from_description(self):
        record = _record_from_api_item(
            {
                "alternate_url": "https://hh.ru/vacancy/123",
                "description": "<p>График работы 2/2 8ч в день.</p>",
                "schedule": {"name": "Сменный график"},
                "employer": {"name": "Магазин"},
                "area": {"name": "Волгоград"},
                "name": "Кассир",
            }
        )

        self.assertEqual(record["schedule_graph"], "2/2 8ч в день")

    def test_schedule_extracts_label_without_separator(self):
        self.assertEqual(
            _schedule("Режим работы 5/2, 8 часов в день", {}),
            "5/2, 8 часов в день",
        )

    def test_vacancy_rejects_whitespace_required_fields(self):
        with self.assertRaises(ValidationError):
            VacancyCreate(position="   ", city="Волгоград")
        with self.assertRaises(ValidationError):
            VacancyCreate(position="Кассир", city="   ")

    def test_vacancy_normalizes_blank_company_and_rejects_invalid_url(self):
        item = VacancyCreate(position=" Кассир ", city=" Волгоград ", company="  ")

        self.assertEqual(item.position, "Кассир")
        self.assertEqual(item.city, "Волгоград")
        self.assertEqual(item.company, "Не указано")
        with self.assertRaises(ValidationError):
            VacancyCreate(
                position="Кассир",
                city="Волгоград",
                link="https://",
            )

    def test_canonical_url_removes_tracking_query(self):
        self.assertEqual(
            canonical_vacancy_url(
                "https://volgograd.hh.ru/vacancy/139764830?utm_source=tracking"
            ),
            (
                "https://volgograd.hh.ru/vacancy/139764830",
                "139764830",
                "volgograd.hh.ru",
            ),
        )

    def test_external_url_is_rejected(self):
        with self.assertRaises(HHSourceError):
            canonical_vacancy_url("https://example.com/vacancy/139764830")

    def test_external_redirect_is_rejected_with_target_host(self):
        handler = _HHRedirectHandler()
        request = Request("https://volgograd.hh.ru/vacancy/123")

        with self.assertRaisesRegex(URLError, "example.com"):
            handler.redirect_request(
                request,
                None,
                302,
                "Found",
                {},
                "https://example.com/vacancy/123",
            )

    def test_http_redirect_on_hh_domain_is_upgraded_to_https(self):
        handler = _HHRedirectHandler()
        request = Request("https://volgograd.hh.ru/vacancy/123")

        redirected = handler.redirect_request(
            request,
            None,
            302,
            "Found",
            {},
            "http://hh.ru/vacancy/123",
        )

        self.assertEqual(redirected.full_url, "https://hh.ru/vacancy/123")

    def test_position_match_accepts_location_suffix_only(self):
        self.assertTrue(
            position_matches(
                "Продавец-кассир (Волгоград, адрес подбираем)",
                "Продавец-кассир",
            )
        )
        self.assertFalse(position_matches("Продавец-консультант", "Продавец"))

    def test_search_request_accepts_date_range_without_result_limit(self):
        request = HHSearchRequest(
            position="Python-разработчик",
            city="Волгоград",
            date_from=date(2026, 11, 1),
            date_to=date(2026, 11, 30),
        )

        self.assertNotIn("limit", request.model_dump())
        self.assertEqual(request.date_from, date(2026, 11, 1))

    def test_search_request_rejects_reversed_date_range(self):
        with self.assertRaises(ValidationError):
            HHSearchRequest(
                position="Python-разработчик",
                city="Волгоград",
                date_from=date(2026, 12, 1),
                date_to=date(2026, 11, 30),
            )
