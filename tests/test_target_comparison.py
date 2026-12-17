import unittest

import main
from app.models.vacancy import VacancyCreate


class TargetComparisonTests(unittest.TestCase):
    def setUp(self):
        main.vacancies.clear()

    def tearDown(self):
        main.load_initial()

    def test_target_average_is_compared_only_with_other_employers(self):
        listings = (
            ("market-1", "Магазин А", "50 000 руб./мес. на руки", "2026-12-10"),
            ("market-2", "Магазин Б", "60 000 руб./мес. на руки", "2026-12-11"),
            ("target-1", "Кулинария Конфетки-Бараночки", "40 000 руб./мес. на руки", "2026-11-20"),
            ("target-2", "Кулинария Конфетки-Бараночки", "50 000 руб./мес. на руки", "2026-12-12"),
        )
        for vacancy_id, company, salary, published in listings:
            item = VacancyCreate(
                id_vacancy=vacancy_id,
                source="hh.ru",
                company=company,
                position="Продавец-кассир",
                city="Волгоград",
                salary_range=salary,
                contract_type="net",
                link=f"https://volgograd.hh.ru/vacancy/{vacancy_id}",
                publication_date=published,
            )
            main.vacancies[vacancy_id] = main.prepare_vacancy(item)

        result = main.build_analysis("Продавец-кассир", "Волгоград")
        comparison = result["target_comparison"]
        self.assertEqual(result["average_salary_net_monthly"], 50_000)
        self.assertEqual(comparison["market_average_salary_net_monthly"], 55_000)
        self.assertEqual(comparison["average_salary_net_monthly"], 45_000)
        self.assertEqual(comparison["difference_percent"], -18)
        self.assertEqual(
            comparison["reference_link"],
            "https://volgograd.hh.ru/vacancy/target-2",
        )
        self.assertIn("10 000 ₽ (18%) ниже рынка", result["draft"]["text"])
