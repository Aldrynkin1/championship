import unittest
from copy import deepcopy
from io import BytesIO

from openpyxl import Workbook, load_workbook

from app import store
from app.services.xlsx_export import build_xlsx
from app.services.xlsx_import import read_xlsx_vacancies


class XlsxTests(unittest.TestCase):
    def setUp(self):
        self.saved_vacancies = deepcopy(store.vacancies)
        self.saved_drafts = deepcopy(store.drafts)
        store.load_initial()

    def tearDown(self):
        store.vacancies.clear()
        store.vacancies.update(self.saved_vacancies)
        store.drafts.clear()
        store.drafts.update(self.saved_drafts)

    def test_exported_report_can_be_imported_without_losing_vacancy_links(self):
        content = build_xlsx("Продавец-кассир", "Волгоград")
        vacancies = read_xlsx_vacancies(content)
        self.assertTrue(vacancies)
        self.assertTrue(any(vacancy.link for vacancy in vacancies))
        workbook = load_workbook(BytesIO(content))
        self.assertEqual(workbook.sheetnames, ["Итоговый отчёт", "Вакансии"])
        self.assertTrue(workbook["Вакансии"]["M2"].hyperlink)
        workbook.close()

    def test_import_normalizes_source_type_and_russian_dates(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.append(["Компания", "Должность", "Город", "Источник", "Тип суммы", "Дата фиксации"])
        sheet.append(["Магазин", "Кассир", "Волгоград", "HH.ru", "до вычета", "17.12.2026"])
        output = BytesIO()
        workbook.save(output)
        record = read_xlsx_vacancies(output.getvalue())[0]
        self.assertEqual(record.source, "hh.ru")
        self.assertEqual(record.contract_type, "gross")
        self.assertEqual(record.fixation_date.isoformat(), "2026-12-17")

    def test_import_allows_blank_optional_dates(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.append(["Должность", "Город", "Дата фиксации", "Дата публикации"])
        sheet.append(["Кассир", "Волгоград", None, None])
        output = BytesIO()
        workbook.save(output)
        record = read_xlsx_vacancies(output.getvalue())[0]
        self.assertIsNotNone(record.fixation_date)
        self.assertIsNone(record.publication_date)

    def test_invalid_workbook_returns_a_clear_error(self):
        with self.assertRaisesRegex(ValueError, "корректной книгой Excel"):
            read_xlsx_vacancies(b"not an xlsx file")


if __name__ == "__main__":
    unittest.main()
