from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel


class LocationBase(BaseModel):
    name: str
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    risk_level: str = "LOW"


class LocationResponse(LocationBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class ZoneBase(BaseModel):
    name: str
    zone_type: str
    polygon_coordinates: List[Any]
    sensitivity_score: float = 1.0


class ZoneCreate(ZoneBase):
    location_id: str


class ZoneResponse(ZoneBase):
    id: str
    location_id: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CameraBase(BaseModel):
    name: str
    location_id: Optional[str] = None
    rtsp_url: Optional[str] = None
    resolution: str = "1920x1080"
    fps: float = 30.0
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class CameraCreate(CameraBase):
    pass


class CameraUpdate(BaseModel):
    name: Optional[str] = None
    location_id: Optional[str] = None
    rtsp_url: Optional[str] = None
    status: Optional[str] = None
    is_active: Optional[bool] = None


class CameraResponse(CameraBase):
    id: str
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    location: Optional[LocationResponse] = None

    class Config:
        from_attributes = True
