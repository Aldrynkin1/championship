import json
import unittest

from app.services.hh import _record_from_html_page
from app.services.hh_salary import _salary_from_job_posting, _salary_from_text


class HHHtmlRecordTests(unittest.TestCase):
    def test_rur_structured_salary_is_rendered_as_rubles(self):
        salary, _ = _salary_from_job_posting(
            {
                "baseSalary": {
                    "currency": "RUR",
                    "value": {"minValue": 50_000, "unitText": "MONTH"},
                }
            },
            "",
        )

        self.assertIn("₽", salary)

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

    def test_explicit_per_shift_text_overrides_structured_day_unit(self):
        job = {
            "@type": "JobPosting",
            "title": "Продавец-кассир",
            "baseSalary": {
                "currency": "RUB",
                "value": {"minValue": 5_000, "unitText": "DAY"},
            },
        }
        html = (
            f'<script type="application/ld+json">{json.dumps(job, ensure_ascii=False)}</script>'
            '<div data-qa="vacancy-salary">'
            "от 5 000 ₽ за смену на руки</div>"
        )

        result = _record_from_html_page(
            html,
            "https://volgograd.hh.ru/vacancy/139983360",
            "139983360",
        )

        self.assertEqual(result["salary_range"], "от 5 000 ₽/смена на руки")
        self.assertEqual(result["contract_type"], "net")

    def test_salary_text_parses_per_shift_unit(self):
        self.assertEqual(
            _salary_from_text("от 3 000 ₽ за смену на руки"),
            ("от 3 000 ₽/смена на руки", "net"),
        )

    def test_salary_basis_comes_from_salary_field_not_other_page_text(self):
        job = {
            "@type": "JobPosting",
            "title": "Продавец-кассир",
            "hiringOrganization": {"name": "Магазин"},
            "jobLocation": {
                "address": {"addressLocality": "Волгоград"},
            },
            "baseSalary": {
                "currency": "RUB",
                "value": {"minValue": 100_800, "unitText": "MONTH"},
            },
        }
        html = (
            f'<script type="application/ld+json">{json.dumps(job, ensure_ascii=False)}</script>'
            '<div data-qa="vacancy-salary">'
            "от 100 800 ₽ за месяц до вычета налогов</div>"
            "<p>100 800 ₽ на руки при другом варианте оформления</p>"
        )

        result = _record_from_html_page(
            html,
            "https://volgograd.hh.ru/vacancy/140679905",
            "140679905",
        )

        self.assertEqual(
            result["salary_range"],
            "от 100 800 ₽/мес. до вычета налогов",
        )
        self.assertEqual(result["contract_type"], "gross")

    def test_json_ld_text_decodes_html_entities(self):
        job = {
            "@type": "JobPosting",
            "title": 'Продавец-кассир в ресторан &quot;Металлург-парк&quot;',
            "hiringOrganization": {"name": "Кафе &amp; Магазин"},
            "jobLocation": {
                "address": {"addressLocality": "Волгоград"},
            },
        }
        html = (
            f'<script type="application/ld+json">{json.dumps(job, ensure_ascii=False)}</script>'
        )

        result = _record_from_html_page(
            html,
            "https://volgograd.hh.ru/vacancy/139983360",
            "139983360",
        )

        self.assertEqual(
            result["position"],
            'Продавец-кассир в ресторан "Металлург-парк"',
        )
        self.assertEqual(result["company"], "Кафе & Магазин")

    def test_extracts_schedule_hours_and_salary_from_hh_display_fields(self):
        job = {
            "@type": "JobPosting",
            "title": "Продавец-кассир",
            "hiringOrganization": {"name": "METRO.Торговые центры"},
            "jobLocation": {
                "address": {"addressLocality": "Волгоград"},
            },
            "description": "<p>Опыт работы не требуется.</p>",
        }
        html = (
            f'<script type="application/ld+json">{json.dumps(job, ensure_ascii=False)}</script>'
            '<div data-qa="vacancy-salary">'
            '<span><data value="52000">52 000 </data><data value="RUB">₽</data>'
            " за месяц до вычета налогов</span></div>"
            '<div data-qa="work-schedule-by-days-text">'
            "<dl><dt>График: </dt><dd><data value=\"5\">5</data>/"
            '<data value="2">2</data></dd></dl></div>'
            '<div data-qa="working-hours-text">'
            "<dl><dt>Рабочие часы: </dt><dd><data value=\"8\">8</data>"
            "</dd></dl></div>"
        )

        result = _record_from_html_page(
            html,
            "https://volgograd.hh.ru/vacancy/140453367",
            "140453367",
        )

        self.assertEqual(result["salary_range"], "52 000 ₽/мес. до вычета налогов")
        self.assertEqual(result["contract_type"], "gross")
        self.assertEqual(result["schedule_graph"], "5/2, 8 ч/день")
