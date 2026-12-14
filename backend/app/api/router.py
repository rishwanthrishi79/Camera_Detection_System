from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.cameras import router as cameras_router
from app.api.v1.events import router as events_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.incidents import router as incidents_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.experiments import router as experiments_router
from app.api.v1.explanations import router as explanations_router
from app.api.v1.face_match import router as face_match_router

# `main.py` already mounts this router at `/api/v1`.  Adding another `/v1`
# here made the actual endpoints `/api/v1/v1/...`, while the frontend calls
# `/api/v1/...`.
api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(cameras_router)
api_router.include_router(events_router)
api_router.include_router(alerts_router)
api_router.include_router(incidents_router)
api_router.include_router(analytics_router)
api_router.include_router(experiments_router)
api_router.include_router(explanations_router)
api_router.include_router(face_match_router)
