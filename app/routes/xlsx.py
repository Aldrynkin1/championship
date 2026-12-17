from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import Response

from app.services.xlsx_export import build_xlsx
from app.services.xlsx_import import read_xlsx_vacancies
from app.store import DuplicateVacancyError, import_vacancy_records

router = APIRouter()
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
XLSX_MEDIA_TYPE = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)


@router.get("/api/export.xlsx")
def export_xlsx(
    position: str = Query(min_length=1),
    city: str = Query(min_length=1),
) -> Response:
    content = build_xlsx(position, city)
    return Response(
        content=content,
        media_type=XLSX_MEDIA_TYPE,
        headers={"Content-Disposition": 'attachment; filename="salary-report.xlsx"'},
    )


@router.post("/api/vacancies/import-xlsx")
async def import_xlsx(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=415, detail="Выберите файл Excel с расширением .xlsx.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Файл Excel превышает лимит 10 МБ.")
    try:
        records = read_xlsx_vacancies(content)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    try:
        imported = import_vacancy_records(records)
    except DuplicateVacancyError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return {"imported": imported}
