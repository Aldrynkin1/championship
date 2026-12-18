from datetime import date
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

    def test_date_range_filters_vacancies_by_inclusive_publication_dates(self):
        for vacancy_id, publication_date in (
            ("before-period", date(2026, 10, 31)),
            ("inside-period", date(2026, 11, 15)),
            ("after-period", date(2026, 12, 1)),
            ("unknown-date", None),
        ):
            record = VacancyCreate(
                id_vacancy=vacancy_id,
                source="hh.ru",
                company="Компания",
                position="Python-разработчик",
                city="Волгоград",
                salary_range="100 000 руб./мес. на руки",
                contract_type="net",
                link=f"https://hh.ru/vacancy/{vacancy_id}",
                publication_date=publication_date,
            )
            main.vacancies[vacancy_id] = main.prepare_vacancy(record)

        result = main.build_analysis(
            "Python-разработчик",
            "Волгоград",
            date(2026, 11, 1),
            date(2026, 11, 30),
        )

        self.assertEqual(result["total"], 1)
        self.assertEqual(result["included"], 1)
        self.assertEqual(
            [row["id_vacancy"] for row in main.selected_vacancies(
                "Python-разработчик",
                "Волгоград",
                date(2026, 11, 1),
                date(2026, 11, 30),
            )],
            ["inside-period"],
        )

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
        metro_vacancy = main.vacancies["140453367"]
        bristol_vacancy = main.vacancies["130329207"]
        self.assertEqual(vacancy["source"], "hh.ru")
        self.assertEqual(vacancy["salary_net_monthly"], 44_849)
        self.assertEqual(metro_vacancy["schedule_graph"], "5/2, 8 ч/день")
        self.assertEqual(
            metro_vacancy["salary_range"], "52 000 ₽/мес. до вычета налогов"
        )
        self.assertEqual(bristol_vacancy["schedule_graph"], "2/2")
        self.assertEqual(result["total"], 20)
        self.assertEqual(result["included"], 18)
        self.assertEqual(result["requires_review"], 2)
        self.assertEqual(result["target_comparison"]["found"], 4)
        self.assertIn("ниже рынка", result["draft"]["text"])
