from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.event_repository import EventRepository
from app.schemas.event import IncidentResponse, IncidentCreate
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/incidents", tags=["Incident Management"])


@router.get("", response_model=List[IncidentResponse])
async def list_incidents(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve security incidents."""
    repo = EventRepository(db)
    incidents = await repo.get_incidents()
    return [IncidentResponse.model_validate(inc) for inc in incidents]


@router.post("", response_model=IncidentResponse)
async def create_incident(
    inc_in: IncidentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Spawn an incident from a detected safety event."""
    repo = EventRepository(db)
    incident = await repo.create_incident(
        event_id=inc_in.event_id,
        severity=inc_in.severity,
        notes=inc_in.notes,
        assigned_user_id=inc_in.assigned_user_id or current_user.id
    )
    return IncidentResponse.model_validate(incident)
