import unittest

from app.services.hh_api_record import _record_from_api_item
from app.services.hh import (
    HHSourceError,
    MAX_SEARCH_RESULTS,
    canonical_vacancy_url,
    position_matches,
)


class HHValidationTests(unittest.TestCase):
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

    def test_position_match_accepts_location_suffix_only(self):
        self.assertTrue(
            position_matches(
                "Продавец-кассир (Волгоград, адрес подбираем)",
                "Продавец-кассир",
            )
        )
        self.assertFalse(position_matches("Продавец-консультант", "Продавец"))

    def test_search_limit_is_capped_at_fifteen(self):
        self.assertEqual(MAX_SEARCH_RESULTS, 15)
