from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventResponse
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/events", tags=["Event Detection"])


@router.get("", response_model=List[EventResponse])
async def list_events(
    limit: int = Query(50, ge=1, le=500),
    event_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve detected safety events (Violence, Crowd, Intrusion, Loitering, etc.)."""
    repo = EventRepository(db)
    events = await repo.get_events(limit=limit, event_type=event_type)
    return [EventResponse.model_validate(e) for e in events]
