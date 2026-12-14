from typing import List, Dict, Any
from pydantic import BaseModel


class SafetyKPIs(BaseModel):
    total_cameras: int
    online_cameras: int
    active_alerts: int
    critical_incidents: int
    events_today: int
    events_this_week: int
    avg_response_time_minutes: float
    false_positive_rate_percent: float
    current_system_risk_level: str


class EventTimeSeriesPoint(BaseModel):
    timestamp: str
    count: int
    violence_count: int
    crowd_count: int
    intrusion_count: int
    loitering_count: int


class LocationRiskDistribution(BaseModel):
    location_id: str
    location_name: str
    incident_count: int
    risk_level: str
    latitude: float
    longitude: float


class ModelPerformanceKPIs(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    fps: float
    avg_latency_ms: float
