from fastapi import APIRouter, HTTPException

from app.api_models import TrudvsemSearchRequest
from app.services.trudvsem import (
    TrudvsemSourceError,
    search_trudvsem_vacancies,
)
from app.store import record_trudvsem_vacancy

router = APIRouter()


@router.post("/api/trudvsem/search")
def search_trudvsem(request: TrudvsemSearchRequest) -> dict:
    try:
        records, method, warnings = search_trudvsem_vacancies(
            request.position,
            request.city,
            request.date_from,
            request.date_to,
        )
    except TrudvsemSourceError as error:
        status_code = error.status_code or 502
        if status_code not in {400, 422, 429, 502}:
            status_code = 502
        raise HTTPException(status_code=status_code, detail=str(error)) from error

    imported = 0
    updated = 0
    for item in records:
        _, existed = record_trudvsem_vacancy(item)
        if existed:
            updated += 1
        else:
            imported += 1
    return {
        "found": len(records),
        "imported": imported,
        "updated": updated,
        "date_from": request.date_from.isoformat() if request.date_from else None,
        "date_to": request.date_to.isoformat() if request.date_to else None,
        "method": method,
        "warnings": warnings,
    }
