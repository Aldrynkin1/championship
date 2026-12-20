from datetime import date
import unittest
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from app.services.hh import HHSourceError, _search_candidates
from app.services.hh_search import _enrich_missing_schedules, search_hh_vacancies
from app.services.hh_parsers import _SearchResultsParser
from app.services.hh_search_pages import MAX_SEARCH_RESPONSE_BYTES, _search_page


class HHSearchParserTests(unittest.TestCase):
    def test_api_forbidden_notice_explains_real_contact_user_agent(self):
        with (
            patch("app.services.hh_search._api_is_configured", return_value=True),
            patch(
                "app.services.hh_search._search_api",
                side_effect=HHSourceError("forbidden", status_code=403),
            ),
            patch("app.services.hh_search._search_candidates", return_value=[]),
            patch(
                "app.services.hh_search._fetch_search_results",
                return_value=([], []),
            ),
        ):
            _, method, _ = search_hh_vacancies(
                "Продавец-кассир",
                "Волгоград",
            )

        self.assertIn("Проверьте формат HH_USER_AGENT", method)
        self.assertIn("Поиск продолжен", method)

    def test_enrich_missing_schedule_from_vacancy_details(self):
        records = [
            {"id_vacancy": "123", "link": "https://hh.ru/vacancy/123", "schedule_graph": ""}
        ]
        with patch(
            "app.services.hh_search.fetch_hh_vacancy",
            return_value=({"schedule_graph": "2/2 8ч в день"}, "official_api"),
        ) as fetch:
            enriched, warnings = _enrich_missing_schedules(records)

        fetch.assert_called_once_with("https://hh.ru/vacancy/123")
        self.assertEqual(enriched[0]["schedule_graph"], "2/2 8ч в день")
        self.assertEqual(warnings, [])

    def test_parser_only_uses_vacancy_title_links(self):
        parser = _SearchResultsParser()
        parser.feed(
            '<a data-qa="serp-item__title" href="https://volgograd.hh.ru/vacancy/123">'
            "<span>Продавец-кассир</span></a>"
            '<a href="https://volgograd.hh.ru/vacancy/456">Other link</a>'
        )
        self.assertEqual(
            parser.items,
            [{"href": "https://volgograd.hh.ru/vacancy/123", "title": "Продавец-кассир"}],
        )

    def test_search_candidates_collects_all_pages_until_hh_returns_no_new_items(self):
        pages = []
        for start, end in ((1, 11), (11, 21), (21, 23), (23, 23)):
            pages.append(
                [
                    {
                        "id_vacancy": str(index),
                        "url": f"https://volgograd.hh.ru/vacancy/{index}",
                    }
                    for index in range(start, end)
                ]
            )
        with patch(
            "app.services.hh_search_pages._search_page",
            side_effect=pages,
        ) as search_page:
            results = _search_candidates(
                "Продавец-кассир",
                "24",
                date(2026, 11, 1),
                date(2026, 11, 30),
            )
        self.assertEqual(len(results), 22)
        self.assertEqual(search_page.call_count, 4)
        self.assertEqual(search_page.call_args_list[-1].args[2], 3)

    def test_public_page_search_includes_date_range_and_salary_unknown_jobs(self):
        body = (
            '<a data-qa="serp-item__title" '
            'href="/vacancy/123">Python-разработчик</a>'
        ).encode()
        with patch(
            "app.services.hh_search_pages._request", return_value=body
        ) as request:
            results = _search_page(
                "Python-разработчик",
                "24",
                page=0,
                date_from=date(2026, 11, 1),
                date_to=date(2026, 11, 30),
            )

        self.assertEqual(len(results), 1)
        query = parse_qs(urlsplit(request.call_args.args[0]).query)
        self.assertEqual(
            request.call_args.kwargs["max_response_bytes"],
            MAX_SEARCH_RESPONSE_BYTES,
        )
        self.assertEqual(query["date_from"], ["2026-11-01T00:00:00+0300"])
        self.assertEqual(query["date_to"], ["2026-11-30T23:59:59+0300"])
        self.assertNotIn("only_with_salary", query)
