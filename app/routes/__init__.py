from fastapi import APIRouter

from app.routes.analysis import router as analysis_router
from app.routes.export import router as export_router
from app.routes.hh import router as hh_router
from app.routes.trudvsem import router as trudvsem_router
from app.routes.vacancies import router as vacancies_router
from app.routes.xlsx import router as xlsx_router

router = APIRouter()
router.include_router(vacancies_router)
router.include_router(hh_router)
router.include_router(trudvsem_router)
router.include_router(analysis_router)
router.include_router(export_router)
router.include_router(xlsx_router)
