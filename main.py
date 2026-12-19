from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.analysis import build_analysis
from app.api_models import HHSearchRequest
from app.config import BASE_DIR, FRONTEND_DIST, TARGET_EMPLOYER_ID, TARGET_EMPLOYER_NAME
from app.routes import router
from app.routes.hh import search_hh
from app.store import (
    drafts,
    load_demo,
    load_initial,
    prepare_vacancy,
    record_trudvsem_vacancy,
    selected_vacancies,
    vacancies,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    load_initial()
    yield


app = FastAPI(
    title="Мониторинг зарплат HoReCa",
    description="Локальный прототип для анализа открытых вакансий и ручных выгрузок.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(router)
app.mount(
    "/assets",
    StaticFiles(directory=FRONTEND_DIST / "assets", check_dir=False),
    name="frontend-assets",
)


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    page = FRONTEND_DIST / "index.html"
    if not page.is_file():
        raise HTTPException(
            status_code=503,
            detail="Frontend not built. Run `cd frontend && npm run build` first.",
        )
    return FileResponse(page)
