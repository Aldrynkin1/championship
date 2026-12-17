from fastapi import APIRouter, Query

from app.analysis import build_analysis
from app.api_models import DraftRequest
from app.store import drafts

router = APIRouter()


@router.get("/api/analysis")
def get_analysis(
    position: str = Query(min_length=1),
    city: str = Query(min_length=1),
) -> dict:
    return build_analysis(position, city)


@router.put("/api/draft")
def update_draft(request: DraftRequest) -> dict:
    key = (request.position.casefold(), request.city.casefold())
    drafts[key] = {"text": request.text, "decision": request.decision}
    return drafts[key]
