from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class ExperimentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    dataset_name: str
    dataset_split: str = "80-10-10"
    backbones_configured: List[str]
    fusion_strategy: str
    hyperparameters: Optional[Dict[str, Any]] = None


class ExperimentResultCreate(BaseModel):
    experiment_id: str
    model_id: Optional[str] = None
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: Optional[float] = None
    fps: float
    inference_latency_ms: float
    model_size_mb: float
    param_count_millions: float
    confusion_matrix: Optional[List[List[int]]] = None
    training_time_minutes: Optional[float] = None


class ExperimentResultResponse(BaseModel):
    id: str
    experiment_id: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: Optional[float] = None
    fps: float
    inference_latency_ms: float
    model_size_mb: float
    param_count_millions: float
    confusion_matrix: Optional[Any] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ExperimentResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    dataset_name: str
    dataset_split: str
    backbones_configured: List[str]
    fusion_strategy: str
    created_at: datetime
    results: List[ExperimentResultResponse] = []

    class Config:
        from_attributes = True
