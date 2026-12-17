from io import BytesIO
from zipfile import BadZipFile, ZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from app.models.vacancy import VacancyCreate
from app.services.xlsx_import_rows import read_workbook

MAX_UNPACKED_BYTES = 20 * 1024 * 1024


def read_xlsx_vacancies(content: bytes) -> list[VacancyCreate]:
    _validate_archive(content)
    try:
        workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
    except (BadZipFile, InvalidFileException, OSError, ValueError) as error:
        raise ValueError("Не удалось прочитать книгу Excel (.xlsx).") from error
    try:
        return read_workbook(workbook)
    finally:
        workbook.close()


def _validate_archive(content: bytes) -> None:
    try:
        with ZipFile(BytesIO(content)) as archive:
            files = archive.infolist()
            unpacked = sum(item.file_size for item in files)
            valid_xlsx = "[Content_Types].xml" in archive.namelist()
    except (BadZipFile, OSError) as error:
        raise ValueError("Файл не является корректной книгой Excel (.xlsx).") from error
    if not valid_xlsx:
        raise ValueError("Файл не является книгой Excel (.xlsx).")
    if len(files) > 1000 or unpacked > MAX_UNPACKED_BYTES:
        raise ValueError("Книга Excel слишком велика для безопасного импорта.")
