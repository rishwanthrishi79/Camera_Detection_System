from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class ExplanationResponse(BaseModel):
    id: str
    prediction_id: str
    method: str
    backbone_weights: Dict[str, float]
    heatmap_file_path: str
    important_regions: Optional[List[Any]] = None
    textual_explanation: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PredictionResponse(BaseModel):
    id: str
    event_id: str
    model_id: str
    predicted_class: str
    confidence: float
    class_probabilities: Dict[str, float]
    inference_time_ms: Optional[float] = None
    explanation: Optional[ExplanationResponse] = None

    class Config:
        from_attributes = True


class EventResponse(BaseModel):
    id: str
    camera_id: str
    zone_id: Optional[str] = None
    event_type: str
    confidence: float
    risk_score: int
    severity: str
    start_time: datetime
    end_time: Optional[datetime] = None
    evidence_frame_path: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    prediction: Optional[PredictionResponse] = None

    class Config:
        from_attributes = True


class AlertResponse(BaseModel):
    id: str
    event_id: str
    camera_id: str
    location_name: Optional[str] = None
    event_type: str
    severity: str
    confidence: float
    status: str
    evidence_image: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True


class AlertStatusUpdate(BaseModel):
    status: str  # ACKNOWLEDGED, INVESTIGATING, RESOLVED, FALSE_POSITIVE


class IncidentCreate(BaseModel):
    event_id: str
    assigned_user_id: Optional[str] = None
    severity: str = "HIGH"
    notes: Optional[str] = None


class IncidentResponse(BaseModel):
    id: str
    event_id: str
    assigned_user_id: Optional[str] = None
    status: str
    severity: str
    notes: Optional[str] = None
    resolution_summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    event: Optional[EventResponse] = None

    class Config:
        from_attributes = True
