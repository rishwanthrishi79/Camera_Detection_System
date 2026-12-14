from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.event_repository import EventRepository
from app.schemas.event import AlertResponse, AlertStatusUpdate
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/alerts", tags=["Alert Engine"])


@router.get("", response_model=List[AlertResponse])
async def list_alerts(
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve system alerts ordered by timestamp."""
    repo = EventRepository(db)
    alerts = await repo.get_alerts(status=status, limit=limit)
    return [AlertResponse.model_validate(a) for a in alerts]


@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(
    alert_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Acknowledge a safety alert."""
    repo = EventRepository(db)
    alert = await repo.update_alert_status(alert_id, "ACKNOWLEDGED")
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return AlertResponse.model_validate(alert)


@router.patch("/{alert_id}/status", response_model=AlertResponse)
async def update_alert_status(
    alert_id: str,
    status_update: AlertStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update alert lifecycle status (INVESTIGATING, RESOLVED, FALSE_POSITIVE)."""
    repo = EventRepository(db)
    alert = await repo.update_alert_status(alert_id, status_update.status)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return AlertResponse.model_validate(alert)
