import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey, JSON, Integer
from sqlalchemy.orm import relationship
from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Location(Base):
    __tablename__ = "locations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False, index=True)
    address = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    risk_level = Column(String(20), default="LOW")  # LOW, MEDIUM, HIGH, CRITICAL
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    cameras = relationship("Camera", back_populates="location")
    zones = relationship("Zone", back_populates="location")


class Zone(Base):
    __tablename__ = "zones"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    location_id = Column(String(36), ForeignKey("locations.id"), nullable=False)
    name = Column(String(100), nullable=False)
    zone_type = Column(String(50), nullable=False)  # RESTRICTED, CROWD_MONITOR, LOITERING, ACCIDENT_PRONE
    polygon_coordinates = Column(JSON, nullable=False)  # List of [x,y] or [lat,lng]
    sensitivity_score = Column(Float, default=1.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    location = relationship("Location", back_populates="zones")
    events = relationship("Event", back_populates="zone")


class Camera(Base):
    __tablename__ = "cameras"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    location_id = Column(String(36), ForeignKey("locations.id"), nullable=True)
    rtsp_url = Column(String(255), nullable=True)  # RTSP URL or MP4 path or webcam index
    resolution = Column(String(20), default="1920x1080")
    fps = Column(Float, default=30.0)
    status = Column(String(20), default="OFFLINE")  # ONLINE, OFFLINE, ERROR
    is_active = Column(Boolean, default=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    location = relationship("Location", back_populates="cameras")
    streams = relationship("CameraStream", back_populates="camera")
    detections = relationship("Detection", back_populates="camera")
    trackings = relationship("Tracking", back_populates="camera")
    events = relationship("Event", back_populates="camera")


class CameraStream(Base):
    __tablename__ = "camera_streams"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    camera_id = Column(String(36), ForeignKey("cameras.id"), nullable=False)
    stream_key = Column(String(100), unique=True, nullable=False)
    codec = Column(String(20), default="h264")
    current_fps = Column(Float, default=0.0)
    is_recording = Column(Boolean, default=False)
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    camera = relationship("Camera", back_populates="streams")
