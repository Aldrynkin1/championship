from uuid import uuid4

from pydantic import ValidationError

from app.models.vacancy import VacancyCreate
from app.services.xlsx_columns import header_columns
from app.services.xlsx_import_values import (
    cell_text,
    contract_type_value,
    date_text,
    source_value,
)


def read_workbook(workbook) -> list[VacancyCreate]:
    for sheet in workbook.worksheets:
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), ())
        columns = header_columns(headers)
        if {"position", "city"}.issubset(columns):
            return _read_rows(sheet, columns)
    raise ValueError("Не найдена таблица с колонками «Должность» и «Город».")


def _read_rows(sheet, columns: dict[str, int]) -> list[VacancyCreate]:
    records = []
    for number, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        if not any(value is not None and str(value).strip() for value in row):
            continue
        data = {
            field: cell_text(row[index]) if index < len(row) else ""
            for field, index in columns.items()
        }
        data["id_vacancy"] = data.get("id_vacancy") or str(uuid4())
        data["company"] = data.get("company") or "Не указано"
        data["source"] = source_value(data.get("source", ""), number)
        data["contract_type"] = contract_type_value(
            data.get("contract_type", ""), number
        )
        fixation_date = date_text(data.get("fixation_date", ""))
        if fixation_date:
            data["fixation_date"] = fixation_date
        else:
            data.pop("fixation_date", None)
        data["publication_date"] = date_text(data.get("publication_date", "")) or None
        try:
            records.append(VacancyCreate.model_validate(data))
        except ValidationError as error:
            detail = error.errors(include_url=False)[0]
            field = ".".join(str(part) for part in detail["loc"])
            raise ValueError(f"Строка {number}: {field}: {detail['msg']}") from error
    if not records:
        raise ValueError("В книге не найдено ни одной строки с вакансией.")
    return records
