import os
from pathlib import Path
from typing import List, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    PROJECT_NAME: str = "Smart City Intelligent Surveillance & Citizen Safety Platform"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "smartcity_super_secret_jwt_key_change_in_production_32bytes"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8  # 8 hours
    
    # Database Settings
    DATABASE_URL: str = "postgresql+asyncpg://postgres:root@localhost:5432/smartcity_db"

    # Local Storage Directory Paths
    STORAGE_BASE_DIR: str = "c:/project/SmartCitySystem/storage"
    EVIDENCE_STORAGE_DIR: str = "c:/project/SmartCitySystem/storage/evidence"
    VIDEO_STORAGE_DIR: str = "c:/project/SmartCitySystem/storage/video_clips"
    HEATMAP_STORAGE_DIR: str = "c:/project/SmartCitySystem/storage/heatmaps"
    MODEL_STORAGE_DIR: str = "c:/project/SmartCitySystem/storage/models"
    REPORTS_STORAGE_DIR: str = "c:/project/SmartCitySystem/storage/reports"
    EXPORTS_STORAGE_DIR: str = "c:/project/SmartCitySystem/storage/exports"

    # AI Model & Risk Thresholds
    YOLO_MODEL_NAME: str = "yolov8n.pt"
    DEFAULT_CONFIDENCE_THRESHOLD: float = 0.5
    RISK_THRESHOLD_HIGH: int = 75
    LOITERING_THRESHOLD_SECONDS: int = 30
    CROWD_DENSITY_THRESHOLD: int = 5

    # CORS Configuration
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(
        # Resolve the file from the repository root so settings are identical
        # whether Uvicorn is started from the root or from `backend/`.
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    def create_storage_directories(self) -> None:
        """Ensure all required host storage directories exist."""
        directories = [
            self.STORAGE_BASE_DIR,
            self.EVIDENCE_STORAGE_DIR,
            self.VIDEO_STORAGE_DIR,
            self.HEATMAP_STORAGE_DIR,
            self.MODEL_STORAGE_DIR,
            self.REPORTS_STORAGE_DIR,
            self.EXPORTS_STORAGE_DIR,
        ]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)


settings = Settings()
settings.create_storage_directories()
