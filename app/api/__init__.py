from fastapi import APIRouter

from app.api.routes.campaigns import router as campaigns_router
from app.api.routes.evaluations import router as evaluations_router
from app.api.routes.schedules import router as schedules_router

api_router = APIRouter()
api_router.include_router(campaigns_router)
api_router.include_router(schedules_router)
api_router.include_router(evaluations_router)

