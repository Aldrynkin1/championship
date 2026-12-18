from datetime import date
import unittest
from unittest.mock import patch

import main
from app.models.vacancy import VacancyCreate


class HHSearchRouteTests(unittest.TestCase):
    def setUp(self):
        main.vacancies.clear()

    def tearDown(self):
        main.load_initial()

    def test_hh_search_fetches_target_employer_separately(self):
        market_item = self._vacancy("market-search", "Магазин", 50_000)
        target_item = self._vacancy(
            "target-search", "Кулинария Конфетки-Бараночки", 45_000
        )
        with patch(
            "app.routes.hh.search_hh_vacancies",
            side_effect=[
                ([market_item], "public_html", []),
                ([target_item], "public_html", []),
            ],
        ) as search:
            result = main.search_hh(
                main.HHSearchRequest(
                    position="Продавец-кассир",
                    city="Волгоград",
                    date_from=date(2026, 11, 1),
                    date_to=date(2026, 11, 30),
                )
            )
        self.assertEqual(
            search.call_args_list[0].args[2:4],
            (date(2026, 11, 1), date(2026, 11, 30)),
        )
        self.assertEqual(
            search.call_args_list[1].kwargs["employer_id"],
            main.TARGET_EMPLOYER_ID,
        )
        self.assertEqual(
            search.call_args_list[1].args[2:4],
            (date(2026, 11, 1), date(2026, 11, 30)),
        )
        self.assertEqual(result["market_found"], 1)
        self.assertEqual(result["target_found"], 1)
        self.assertEqual(result["found"], 2)

    @staticmethod
    def _vacancy(vacancy_id: str, company: str, salary: int) -> dict:
        item = VacancyCreate(
            id_vacancy=vacancy_id,
            source="hh.ru",
            company=company,
            position="Продавец-кассир",
            city="Волгоград",
            salary_range=f"{salary} руб./мес. на руки",
            contract_type="net",
            link=f"https://volgograd.hh.ru/vacancy/{vacancy_id}",
        )
        return item.model_dump(mode="json")
