import csv
import io
from datetime import date

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.date_ranges import date_range_error
from app.services.export_data import CSV_HEADERS, export_row
from app.store import selected_vacancies

router = APIRouter()


@router.get("/api/export.csv")
def export_csv(
    position: str = Query(min_length=1),
    city: str = Query(min_length=1),
    date_from: date | None = None,
    date_to: date | None = None,
) -> StreamingResponse:
    error = date_range_error(date_from, date_to)
    if error:
        raise HTTPException(status_code=422, detail=error)
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(CSV_HEADERS)
    for row in selected_vacancies(position, city, date_from, date_to):
        writer.writerow(export_row(row))
    content = "\ufeff" + output.getvalue()
    return StreamingResponse(
        iter([content]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="salary-monitoring.csv"'},
    )
