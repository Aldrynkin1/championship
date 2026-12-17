import json
import unittest

from app.services.hh import _record_from_html_page


class HHHtmlRecordTests(unittest.TestCase):
    def test_structured_vacancy_data_extracts_fields(self):
        job = {
            "@context": "https://schema.org/",
            "@type": "JobPosting",
            "title": "Продавец-кассир (Волгоград)",
            "hiringOrganization": {"name": "Fix Price"},
            "jobLocation": {
                "address": {"addressLocality": "Волгоград"},
            },
            "baseSalary": {
                "currency": "RUB",
                "value": {
                    "minValue": 48_700,
                    "maxValue": 54_400,
                    "unitText": "MONTH",
                },
            },
            "datePosted": "2026-12-14T12:41:46+03:00",
            "description": "<p>График – 2/2 или 5/2.</p><p>Обучение. ДМС. Питание.</p>",
        }
        html = (
            f'<script type="application/ld+json">{json.dumps(job, ensure_ascii=False)}</script>'
            "<p>от 48 700 до 54 400 ₽/мес. до вычета налогов</p>"
        )
        result = _record_from_html_page(
            html,
            "https://volgograd.hh.ru/vacancy/139764830",
            "139764830",
        )
        self.assertEqual(result["company"], "Fix Price")
        self.assertEqual(result["contract_type"], "gross")
        self.assertEqual(result["schedule_graph"], "2/2 или 5/2")
        self.assertEqual(result["working_conditions"], "ДМС, Питание, Обучение")
        self.assertEqual(result["publication_date"], "2026-12-14")

    def test_salary_basis_uses_label_near_amount(self):
        job = {
            "@type": "JobPosting",
            "title": "Продавец-кассир",
            "hiringOrganization": {"name": "Кулинария Конфетки-Бараночки"},
            "jobLocation": {
                "address": {"addressLocality": "Волгоград"},
            },
            "baseSalary": {
                "currency": "RUB",
                "value": {"minValue": 45_000, "unitText": "MONTH"},
            },
        }
        html = (
            f'<script type="application/ld+json">{json.dumps(job, ensure_ascii=False)}</script>'
            "<p>от 45 000 ₽ за месяц на руки</p>"
            "<p>до вычета налогов — выбор типа суммы в настройках работодателя</p>"
        )
        result = _record_from_html_page(
            html,
            "https://volgograd.hh.ru/vacancy/140071929",
            "140071929",
        )
        self.assertEqual(result["contract_type"], "net")
        self.assertIn("на руки", result["salary_range"])
