import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey, JSON, Integer, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    dataset_name = Column(String(100), nullable=False)
    dataset_split = Column(String(50), default="80-10-10")
    backbones_configured = Column(JSON, nullable=False)  # list of backbones tested
    fusion_strategy = Column(String(50), nullable=False)  # EARLY, INTERMEDIATE, ATTENTION, LATE, SINGLE_CNN, SINGLE_VIT, SINGLE_TEMP
    hyperparameters = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    results = relationship("ExperimentResult", back_populates="experiment")


class ExperimentResult(Base):
    __tablename__ = "experiment_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    experiment_id = Column(String(36), ForeignKey("experiments.id"), nullable=False)
    model_id = Column(String(36), ForeignKey("models.id"), nullable=True)
    accuracy = Column(Float, nullable=False)
    precision = Column(Float, nullable=False)
    recall = Column(Float, nullable=False)
    f1_score = Column(Float, nullable=False)
    roc_auc = Column(Float, nullable=True)
    fps = Column(Float, nullable=False)
    inference_latency_ms = Column(Float, nullable=False)
    model_size_mb = Column(Float, nullable=False)
    param_count_millions = Column(Float, nullable=False)
    confusion_matrix = Column(JSON, nullable=True)
    training_time_minutes = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    experiment = relationship("Experiment", back_populates="results")
    model = relationship("Model", back_populates="experiment_results")
