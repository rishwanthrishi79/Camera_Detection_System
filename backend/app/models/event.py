import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey, JSON, Integer, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Detection(Base):
    __tablename__ = "detections"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    camera_id = Column(String(36), ForeignKey("cameras.id"), nullable=False)
    frame_id = Column(Integer, nullable=False)
    class_name = Column(String(50), nullable=False)  # person, car, bus, truck, motorcycle, bicycle, bag, etc.
    confidence = Column(Float, nullable=False)
    bounding_box = Column(JSON, nullable=False)  # [x_min, y_min, x_max, y_max]
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    camera = relationship("Camera", back_populates="detections")


class Tracking(Base):
    __tablename__ = "trackings"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    camera_id = Column(String(36), ForeignKey("cameras.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True)
    class_name = Column(String(50), nullable=False)
    bounding_box = Column(JSON, nullable=False)
    center_coordinates = Column(JSON, nullable=False)  # [x, y]
    velocity = Column(JSON, nullable=True)  # [vx, vy]
    movement_direction = Column(String(50), nullable=True)
    track_history = Column(JSON, nullable=True)  # list of past center coordinates
    entry_timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    exit_timestamp = Column(DateTime(timezone=True), nullable=True)

    camera = relationship("Camera", back_populates="trackings")


class Event(Base):
    __tablename__ = "events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    camera_id = Column(String(36), ForeignKey("cameras.id"), nullable=False)
    zone_id = Column(String(36), ForeignKey("zones.id"), nullable=True)
    event_type = Column(String(50), nullable=False, index=True)  # VIOLENCE, FIGHTING, CROWD, INTRUSION, LOITERING, ABANDONED_OBJECT, FALL, TRAFFIC
    confidence = Column(Float, nullable=False)
    risk_score = Column(Integer, nullable=False)  # 0 to 100
    severity = Column(String(20), nullable=False, index=True)  # LOW, MEDIUM, HIGH, CRITICAL
    start_time = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    end_time = Column(DateTime(timezone=True), nullable=True)
    evidence_frame_path = Column(String(255), nullable=True)
    details = Column(JSON, nullable=True)

    camera = relationship("Camera", back_populates="events")
    zone = relationship("Zone", back_populates="events")
    alerts = relationship("Alert", back_populates="event")
    incidents = relationship("Incident", back_populates="event")
    evidence = relationship("Evidence", back_populates="event")
    prediction = relationship("Prediction", back_populates="event", uselist=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    event_id = Column(String(36), ForeignKey("events.id"), nullable=False)
    camera_id = Column(String(36), ForeignKey("cameras.id"), nullable=False)
    location_name = Column(String(100), nullable=True)
    event_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=False)
    status = Column(String(30), default="NEW", index=True)  # NEW, ACKNOWLEDGED, INVESTIGATING, RESOLVED, FALSE_POSITIVE
    evidence_image = Column(String(255), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("Event", back_populates="alerts")


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    event_id = Column(String(36), ForeignKey("events.id"), nullable=False)
    assigned_user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    status = Column(String(30), default="OPEN", index=True)  # OPEN, IN_PROGRESS, ESCALATED, RESOLVED, CLOSED
    severity = Column(String(20), nullable=False)
    notes = Column(Text, nullable=True)
    resolution_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    event = relationship("Event", back_populates="incidents")
    assigned_user = relationship("User", back_populates="assigned_incidents")


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    event_id = Column(String(36), ForeignKey("events.id"), nullable=False)
    evidence_type = Column(String(30), nullable=False)  # FRAME_IMAGE, HEATMAP_IMAGE, VIDEO_CLIP, ATTENTION_MAP
    file_path = Column(String(255), nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("Event", back_populates="evidence")
