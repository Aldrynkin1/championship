from datetime import date
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from app.analysis import build_analysis
from app.services.export_data import CSV_HEADERS, export_row
from app.store import selected_vacancies


def build_xlsx(
    position: str,
    city: str,
    date_from: date | None = None,
    date_to: date | None = None,
) -> bytes:
    vacancies = selected_vacancies(position, city, date_from, date_to)
    analysis = build_analysis(position, city, date_from, date_to)
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Итоговый отчёт"
    comparison = analysis["target_comparison"]
    summary.append(["Показатель", "Значение"])
    summary_rows = [
        ("Должность", position),
        ("Город", city),
        ("Дата публикации с", date_from.isoformat() if date_from else ""),
        ("Дата публикации по", date_to.isoformat() if date_to else ""),
        ("Вакансий в выборке", analysis["total"]),
        ("Учтено в расчёте", analysis["included"]),
        ("Нужна проверка", analysis["requires_review"]),
        ("Средняя зарплата на руки", analysis["average_salary_net_monthly"]),
        ("Целевая компания", comparison["company"]),
        ("Средняя целевой компании", comparison["average_salary_net_monthly"]),
        ("Средняя остальных работодателей", comparison["market_average_salary_net_monthly"]),
        ("Разница с рынком", comparison["difference_net_monthly"]),
        ("Вывод", analysis["draft"]["text"]),
    ]
    for row in summary_rows:
        summary.append(list(row))
    vacancy_sheet = workbook.create_sheet("Вакансии")
    vacancy_sheet.append(CSV_HEADERS)
    for vacancy in vacancies:
        vacancy_sheet.append(export_row(vacancy))
    _style_sheet(summary)
    _style_sheet(vacancy_sheet)
    link_column = CSV_HEADERS.index("Ссылка") + 1
    for row_number in range(2, vacancy_sheet.max_row + 1):
        cell = vacancy_sheet.cell(row_number, link_column)
        if cell.value:
            cell.hyperlink = cell.value
            cell.style = "Hyperlink"
    output = BytesIO()
    workbook.save(output)
    workbook.close()
    return output.getvalue()


def _style_sheet(sheet) -> None:
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    for cell in sheet[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = PatternFill("solid", fgColor="5044CF")
    for column in sheet.columns:
        index = column[0].column
        longest = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[get_column_letter(index)].width = min(
            max(longest + 2, 14), 48
        )
