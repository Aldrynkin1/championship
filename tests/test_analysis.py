import unittest

import main
from app.analysis_metrics import condition_counts
from app.models.vacancy import VacancyCreate


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        main.vacancies.clear()
        main.drafts.clear()
        main.load_demo()

    def tearDown(self):
        main.load_initial()

    def test_condition_counts_merge_case_variants_per_vacancy(self):
        counts = condition_counts(
            [
                {"working_conditions": "Премии, премии, Обучение"},
                {"working_conditions": "премии, обучение"},
            ]
        )

        self.assertEqual(
            counts,
            [
                {"name": "Премии", "count": 2},
                {"name": "Обучение", "count": 2},
            ],
        )

    def test_exact_position_and_city_filter_keeps_unrelated_rows_out(self):
        self.assertEqual(main.selected_vacancies("Продавец-кассир", "Волжский"), [])

    def test_synthetic_rows_are_excluded_when_real_records_exist(self):
        record = VacancyCreate(
            id_vacancy="real-001",
            source="hh.ru",
            company="Проверяемая компания",
            position="Продавец-кассир",
            city="Волгоград",
            salary_range="100 000 руб./мес. до вычета",
            contract_type="gross",
            link="https://hh.ru/vacancy/123",
        )
        main.vacancies[record.id_vacancy] = main.prepare_vacancy(record)
        result = main.build_analysis("Продавец-кассир", "Волгоград")
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["included"], 1)
        self.assertEqual(result["average_salary_net_monthly"], 87_000)
        self.assertIn("синтетические записи исключены", result["draft"]["text"])

    def test_real_vacancy_without_source_link_requires_review(self):
        record = VacancyCreate(
            id_vacancy="unlinked-001",
            source="avito.ru",
            company="Компания",
            position="Продавец-кассир",
            city="Волгоград",
            salary_range="50 000 руб./мес. до вычета",
        )
        prepared = main.prepare_vacancy(record)
        self.assertEqual(prepared["salary_status"], "accepted")
        self.assertEqual(prepared["review_status"], "requires_review")

    def test_startup_snapshot_has_market_and_target_companies(self):
        main.load_initial()
        result = main.build_analysis("Продавец-кассир", "Волгоград")
        vacancy = main.vacancies["139764830"]
        self.assertEqual(vacancy["source"], "hh.ru")
        self.assertEqual(vacancy["salary_net_monthly"], 44_849)
        self.assertEqual(result["total"], 20)
        self.assertEqual(result["included"], 17)
        self.assertEqual(result["requires_review"], 3)
        self.assertEqual(result["target_comparison"]["found"], 4)
        self.assertIn("ниже рынка", result["draft"]["text"])
