import unittest
from unittest.mock import patch

from app.services.hh import _search_candidates
from app.services.hh_parsers import _SearchResultsParser


class HHSearchParserTests(unittest.TestCase):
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

    def test_search_candidates_collect_multiple_pages_with_bounded_overfetch(self):
        pages = [
            [
                {"id_vacancy": str(index), "url": f"https://volgograd.hh.ru/vacancy/{index}"}
                for index in range(start, end)
            ]
            for start, end in ((1, 7), (7, 11))
        ]
        with patch(
            "app.services.hh_search_pages._search_page",
            side_effect=pages,
        ) as search_page:
            results = _search_candidates("Продавец-кассир", "24", 5)
        self.assertEqual(len(results), 10)
        self.assertEqual(search_page.call_count, 2)
