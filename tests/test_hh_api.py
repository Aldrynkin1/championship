import json
import unittest
from datetime import date
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from app.services.hh_api import _search_api


class HHApiSearchTests(unittest.TestCase):
    def test_search_reads_every_available_page_with_date_bounds(self):
        responses = [
            {
                "pages": 2,
                "items": [self._item("101", "2026-11-02T10:00:00+0300")],
            },
            {
                "pages": 2,
                "items": [self._item("102", "2026-11-28T10:00:00+0300")],
            },
        ]
        requested_urls = []

        def response_for_url(url, accept):
            requested_urls.append(url)
            page = int(parse_qs(urlsplit(url).query)["page"][0])
            return json.dumps(responses[page]).encode()

        with patch(
            "app.services.hh_api._request", side_effect=response_for_url
        ):
            records = _search_api(
                "Python-разработчик",
                "24",
                date(2026, 11, 1),
                date(2026, 11, 30),
            )

        self.assertEqual([record["id_vacancy"] for record in records], ["101", "102"])
        self.assertEqual(len(requested_urls), 2)
        first_query = parse_qs(urlsplit(requested_urls[0]).query)
        self.assertEqual(first_query["per_page"], ["100"])
        self.assertEqual(first_query["date_from"], ["2026-11-01T00:00:00+0300"])
        self.assertEqual(first_query["date_to"], ["2026-11-30T23:59:59+0300"])
        self.assertNotIn("only_with_salary", first_query)

    @staticmethod
    def _item(vacancy_id: str, published_at: str) -> dict:
        return {
            "id": vacancy_id,
            "name": "Python-разработчик",
            "alternate_url": f"https://volgograd.hh.ru/vacancy/{vacancy_id}",
            "published_at": published_at,
            "salary": None,
            "employer": {"name": "Компания"},
            "area": {"name": "Волгоград"},
        }
