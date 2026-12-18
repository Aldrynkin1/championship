from fastapi import APIRouter, HTTPException

from app.api_models import HHLinkRequest, HHSearchRequest
from app.config import TARGET_EMPLOYER_ID, TARGET_EMPLOYER_NAME
from app.services.hh import HHSourceError, fetch_hh_vacancy, search_hh_vacancies
from app.store import record_hh_vacancy

router = APIRouter()


@router.post("/api/hh/import-url")
def import_hh_url(request: HHLinkRequest) -> dict:
    try:
        raw_record, method = fetch_hh_vacancy(request.url)
    except HHSourceError as error:
        _raise_hh_error(error)
    record, existed = record_hh_vacancy(raw_record)
    return {
        "imported": int(not existed),
        "updated": int(existed),
        "method": method,
        "vacancy": record,
    }


@router.post("/api/hh/search")
def search_hh(request: HHSearchRequest) -> dict:
    try:
        market, method, warnings = search_hh_vacancies(
            request.position, request.city, request.date_from, request.date_to
        )
        target, target_method, target_warnings = _search_target(request, method)
    except HHSourceError as error:
        _raise_hh_error(error)
    records = _merge_records(market, target)
    imported, updated = _save_records(records)
    return {
        "found": len(records),
        "market_found": len(market),
        "target_found": len(target),
        "imported": imported,
        "updated": updated,
        "date_from": request.date_from.isoformat() if request.date_from else None,
        "date_to": request.date_to.isoformat() if request.date_to else None,
        "method": " · ".join(dict.fromkeys((method, target_method))),
        "warnings": warnings + target_warnings,
    }


def _search_target(request: HHSearchRequest, fallback_method: str) -> tuple[list[dict], str, list[str]]:
    try:
        return search_hh_vacancies(
            request.position,
            request.city,
            request.date_from,
            request.date_to,
            employer_id=TARGET_EMPLOYER_ID,
        )
    except HHSourceError as error:
        if error.status_code == 429:
            raise
        warning = f"Не удалось отдельно найти вакансии «{TARGET_EMPLOYER_NAME}»: {error}"
        return [], fallback_method, [warning]


def _merge_records(market: list[dict], target: list[dict]) -> list[dict]:
    by_id = {row["id_vacancy"]: row for row in market}
    by_id.update({row["id_vacancy"]: row for row in target})
    return list(by_id.values())


def _save_records(records: list[dict]) -> tuple[int, int]:
    imported = 0
    updated = 0
    for item in records:
        _, existed = record_hh_vacancy(item)
        if existed:
            updated += 1
        else:
            imported += 1
    return imported, updated


def _raise_hh_error(error: HHSourceError) -> None:
    codes = {400: 422, 404: 404, 422: 422, 429: 429}
    status_code = codes.get(error.status_code, 502)
    raise HTTPException(status_code=status_code, detail=str(error)) from error
