import unittest
from unittest.mock import Mock, patch

import main
from app.services.trudvsem import (
    TrudvsemSourceError,
    _request_page,
    map_trudvsem_record,
    search_trudvsem_vacancies,
)


class TrudvsemTests(unittest.TestCase):
    def setUp(self):
        main.vacancies.clear()

    def tearDown(self):
        main.load_initial()

    def test_mapper_creates_stable_trudvsem_record(self):
        mapped, warning = map_trudvsem_record(
            {
                "vacancy": {
                    "id": "12345",
                    "job-name": "Повар",
                    "company": {"name": "Кафе Тест"},
                    "addresses": {
                        "address": [{"location": "г. Волгоград, улица Тестовая"}]
                    },
                    "salary_min": 30000,
                    "salary_max": 42000,
                    "currency": "руб.",
                    "creation-date": "2026-12-10T10:00:00+03:00",
                    "vac_url": "https://trudvsem.ru/vacancy/card/12345",
                    "schedule": "Полный день",
                }
            },
            requested_city="Волгоград",
        )
        self.assertIsNone(warning)
        self.assertEqual(mapped["id_vacancy"], "trudvsem:12345")
        self.assertEqual(mapped["source"], "trudvsem.ru")
        self.assertEqual(mapped["contract_type"], "unknown")
        self.assertEqual(mapped["publication_date"], "2026-12-10")
        self.assertIn("30000", mapped["salary_range"])
        self.assertEqual(mapped["city"], "Волгоград")
        self.assertEqual(
            mapped["link"], "https://trudvsem.ru/vacancy/card/12345"
        )

    def test_request_uses_official_api_path_and_rejects_api_error_payload(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return None

            def geturl(self):
                return "https://opendata.trudvsem.ru/api/v1/vacancies"

            def read(self, _):
                return b'{"status":"500","meta":{"error":"bad offset"}}'

        opener = Mock()
        opener.open.return_value = FakeResponse()
        with patch(
            "app.services.trudvsem.build_opener",
            return_value=opener,
        ):
            with self.assertRaisesRegex(TrudvsemSourceError, "ошибку API 500"):
                _request_page({"text": "повар", "limit": 100, "offset": 0})

        url = opener.open.call_args.args[0].full_url
        self.assertEqual(
            url.split("?")[0],
            "https://opendata.trudvsem.ru/api/v1/vacancies",
        )

    def test_request_retries_temporary_gateway_error_once(self):
        from urllib.error import HTTPError

        class FakeResponse:
            def __init__(self, body):
                self.body = body

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return None

            def geturl(self):
                return "https://opendata.trudvsem.ru/api/v1/vacancies"

            def read(self, _):
                return self.body

        opener = Mock()
        opener.open.side_effect = [
            HTTPError("https://opendata.trudvsem.ru/api/v1/vacancies", 502, "Bad Gateway", {}, None),
            FakeResponse(b'{"status":"200","results":{"vacancies":[]}}'),
        ]
        with (
            patch("app.services.trudvsem.build_opener", return_value=opener),
            patch("app.services.trudvsem.time.sleep") as sleep,
        ):
            payload = _request_page({"text": "повар", "limit": 100, "offset": 0})

        self.assertEqual(payload["status"], "200")
        self.assertEqual(opener.open.call_count, 2)
        sleep.assert_called_once_with(0.5)

    def test_request_retries_api_gateway_error_once(self):
        class FakeResponse:
            def __init__(self, body):
                self.body = body

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return None

            def geturl(self):
                return "https://opendata.trudvsem.ru/api/v1/vacancies"

            def read(self, _):
                return self.body

        opener = Mock()
        opener.open.side_effect = [
            FakeResponse(b'{"status":"502","meta":{"error":"temporary failure"}}'),
            FakeResponse(b'{"status":"200","results":{"vacancies":[]}}'),
        ]
        with (
            patch("app.services.trudvsem.build_opener", return_value=opener),
            patch("app.services.trudvsem.time.sleep") as sleep,
        ):
            payload = _request_page({"text": "повар", "limit": 100, "offset": 0})

        self.assertEqual(payload["status"], "200")
        self.assertEqual(opener.open.call_count, 2)
        sleep.assert_called_once_with(0.5)

    def test_search_pages_by_page_number_and_filters_publication_dates_locally(self):
        vacancy = {
            "vacancy": {
                "id": "12345",
                "job-name": "Повар",
                "company": {"name": "Кафе Тест"},
                "addresses": {
                    "address": [{"location": "Волгоград, улица Тестовая"}]
                },
                "creation-date": "2026-12-10T10:00:00+03:00",
                "date_modify": "2026-12-18T10:00:00+03:00",
                "vac_url": "https://trudvsem.ru/vacancy/card/12345",
            }
        }
        pages = [
            {
                "status": "200",
                "meta": {"total": 101},
                "results": {"vacancies": [vacancy] * 100},
            },
            {
                "status": "200",
                "meta": {"total": 101},
                "results": {"vacancies": [vacancy]},
            },
        ]
        from datetime import date

        with patch(
            "app.services.trudvsem._request_page",
            side_effect=pages,
        ) as request_page:
            records, method, warnings = search_trudvsem_vacancies(
                "Повар",
                "Волгоград",
                date(2026, 12, 1),
                date(2026, 12, 31),
            )

        self.assertEqual(method, "official_api")
        self.assertEqual(len(records), 1)
        self.assertEqual(warnings, [])
        self.assertEqual(
            [call.args[0]["offset"] for call in request_page.call_args_list],
            [0, 1],
        )
        self.assertTrue(
            all(
                "modifiedFrom" not in call.args[0]
                and "modifiedTo" not in call.args[0]
                for call in request_page.call_args_list
            )
        )

    def test_route_preserves_rejected_record_on_repeat_search(self):
        records = [
            {
                "id_vacancy": "trudvsem:repeat",
                "source": "trudvsem.ru",
                "company": "Кафе Тест",
                "position": "Повар",
                "city": "Волгоград",
                "salary_range": "35000 руб./мес.",
                "contract_type": "unknown",
                "schedule_graph": "",
                "working_conditions": "",
                "link": "https://trudvsem.ru/vacancy/repeat",
                "publication_date": "2026-12-10",
            }
        ]
        from datetime import date

        main.record_trudvsem_vacancy(records[0])
        main.vacancies["trudvsem:repeat"]["review_status"] = "rejected"
        # Call the route function directly, because this test covers store behavior.
        from app.routes.trudvsem import search_trudvsem
        from app.api_models import TrudvsemSearchRequest

        with patch(
            "app.routes.trudvsem.search_trudvsem_vacancies",
            return_value=(records, "official_api", []),
        ):
            response = search_trudvsem(
                TrudvsemSearchRequest(
                    position="Повар",
                    city="Волгоград",
                    date_from=date(2026, 12, 1),
                    date_to=date(2026, 12, 31),
                )
            )
        self.assertEqual(response["found"], 1)
        self.assertEqual(response["updated"], 1)
        self.assertEqual(
            main.vacancies["trudvsem:repeat"]["review_status"],
            "rejected",
        )


if __name__ == "__main__":
    unittest.main()
