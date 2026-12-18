from datetime import date

from fastapi import APIRouter, HTTPException, Query

from app.date_ranges import date_range_error
from app.analysis import build_analysis
from app.api_models import DraftRequest
from app.store import draft_key, drafts

router = APIRouter()


@router.get("/api/analysis")
def get_analysis(
    position: str = Query(min_length=1),
    city: str = Query(min_length=1),
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    error = date_range_error(date_from, date_to)
    if error:
        raise HTTPException(status_code=422, detail=error)
    return build_analysis(position, city, date_from, date_to)


@router.put("/api/draft")
def update_draft(request: DraftRequest) -> dict:
    key = draft_key(
        request.position, request.city, request.date_from, request.date_to
    )
    drafts[key] = {"text": request.text, "decision": request.decision}
    return drafts[key]
