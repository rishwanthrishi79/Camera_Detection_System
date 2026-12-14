import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey, JSON, Integer, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Model(Base):
    __tablename__ = "models"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    architecture = Column(String(100), nullable=False)  # CNN_VIT_TEMPORAL_FUSION
    version = Column(String(20), nullable=False)
    backbones_used = Column(JSON, nullable=False)  # ["ResNet50", "Swin-T", "R2Plus1D"]
    fusion_strategy = Column(String(50), nullable=False)  # EARLY, INTERMEDIATE, ATTENTION, LATE
    weights_path = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    predictions = relationship("Prediction", back_populates="model")
    experiment_results = relationship("ExperimentResult", back_populates="model")


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    event_id = Column(String(36), ForeignKey("events.id"), nullable=False)
    model_id = Column(String(36), ForeignKey("models.id"), nullable=False)
    predicted_class = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    class_probabilities = Column(JSON, nullable=False)  # Dict of class: prob
    inference_time_ms = Column(Float, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("Event", back_populates="prediction")
    model = relationship("Model", back_populates="predictions")
    explanation = relationship("Explanation", back_populates="prediction", uselist=False)


class Explanation(Base):
    __tablename__ = "explanations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    prediction_id = Column(String(36), ForeignKey("predictions.id"), nullable=False)
    method = Column(String(50), default="Grad-CAM++")  # Grad-CAM, Grad-CAM++, IntegratedGradients, AttentionVisualization
    backbone_weights = Column(JSON, nullable=False)  # {"cnn_weight": 0.45, "vit_weight": 0.35, "temporal_weight": 0.20}
    heatmap_file_path = Column(String(255), nullable=False)
    important_regions = Column(JSON, nullable=True)  # Bounding boxes / salient region coords
    textual_explanation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    prediction = relationship("Prediction", back_populates="explanation")
