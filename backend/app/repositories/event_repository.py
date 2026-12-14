from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import func
from app.models.event import Event, Alert, Incident, Evidence
from app.models.ai import Prediction, Explanation


class EventRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_events(self, limit: int = 50, event_type: Optional[str] = None) -> List[Event]:
        stmt = select(Event).options(
            selectinload(Event.camera),
            selectinload(Event.prediction).selectinload(Prediction.explanation)
        ).order_by(Event.start_time.desc())

        if event_type:
            stmt = stmt.where(Event.event_type == event_type)
        
        stmt = stmt.limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_event(
        self,
        camera_id: str,
        event_type: str,
        confidence: float,
        risk_score: int,
        severity: str,
        zone_id: Optional[str] = None,
        evidence_frame_path: Optional[str] = None,
        details: Optional[dict] = None
    ) -> Event:
        event = Event(
            camera_id=camera_id,
            zone_id=zone_id,
            event_type=event_type,
            confidence=confidence,
            risk_score=risk_score,
            severity=severity,
            evidence_frame_path=evidence_frame_path,
            details=details
        )
        self.db.add(event)
        await self.db.flush()
        return event

    async def create_alert(
        self,
        event_id: str,
        camera_id: str,
        event_type: str,
        severity: str,
        confidence: float,
        location_name: Optional[str] = None,
        evidence_image: Optional[str] = None
    ) -> Alert:
        alert = Alert(
            event_id=event_id,
            camera_id=camera_id,
            location_name=location_name,
            event_type=event_type,
            severity=severity,
            confidence=confidence,
            status="NEW",
            evidence_image=evidence_image
        )
        self.db.add(alert)
        await self.db.flush()
        return alert

    async def get_alerts(self, status: Optional[str] = None, limit: int = 50) -> List[Alert]:
        stmt = select(Alert).order_by(Alert.timestamp.desc())
        if status:
            stmt = stmt.where(Alert.status == status)
        stmt = stmt.limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update_alert_status(self, alert_id: str, status: str) -> Optional[Alert]:
        stmt = select(Alert).where(Alert.id == alert_id)
        result = await self.db.execute(stmt)
        alert = result.scalars().first()
        if alert:
            alert.status = status
            await self.db.flush()
        return alert

    async def create_incident(self, event_id: str, severity: str, notes: Optional[str] = None, assigned_user_id: Optional[str] = None) -> Incident:
        incident = Incident(
            event_id=event_id,
            assigned_user_id=assigned_user_id,
            severity=severity,
            status="OPEN",
            notes=notes
        )
        self.db.add(incident)
        await self.db.flush()
        return incident

    async def get_incidents(self, limit: int = 50) -> List[Incident]:
        stmt = select(Incident).options(
            selectinload(Incident.event),
            selectinload(Incident.assigned_user)
        ).order_by(Incident.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()
