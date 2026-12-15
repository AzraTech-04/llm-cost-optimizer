from fastapi import APIRouter

from app.api.routes.intake import router as intake_router
from app.api.routes.leads import router as leads_router
from app.api.routes.models import router as models_router
from app.api.routes.optimize import router as optimize_router
from app.api.routes.reports import router as reports_router

api_router = APIRouter()
api_router.include_router(models_router)
api_router.include_router(optimize_router)
api_router.include_router(intake_router)
api_router.include_router(reports_router)
api_router.include_router(leads_router)
