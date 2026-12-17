import csv
import io

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from app.services.export_data import CSV_HEADERS, export_row
from app.store import selected_vacancies

router = APIRouter()


@router.get("/api/export.csv")
def export_csv(
    position: str = Query(min_length=1),
    city: str = Query(min_length=1),
) -> StreamingResponse:
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(CSV_HEADERS)
    for row in selected_vacancies(position, city):
        writer.writerow(export_row(row))
    content = "\ufeff" + output.getvalue()
    return StreamingResponse(
        iter([content]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="salary-monitoring.csv"'},
    )
