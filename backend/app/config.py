"""
Application Configuration Settings
Loads environment variables with type validation and sensible fallbacks.
"""

import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Real-Time ISL Recognition and Speech Conversion API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", 8000))
    
    # CORS Origins (Comma-separated in env)
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "https://*.vercel.app",
        "*"
    ]
    
    # Database URL: defaults to local async SQLite; switches to PostgreSQL via env
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///./isl_recognition.db"
    )
    
    # Machine Learning Settings
    MODEL_PATH: str = os.getenv("MODEL_PATH", "ml/saved_models/best_isl_bilstm.pt")
    MODEL_METADATA_PATH: str = os.getenv("MODEL_METADATA_PATH", "ml/saved_models/model_metadata.json")
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", 0.70))
    SEQUENCE_LENGTH: int = int(os.getenv("SEQUENCE_LENGTH", 30))
    FEATURE_DIM: int = int(os.getenv("FEATURE_DIM", 225))
    
    # Temporal smoothing
    SMOOTHING_WINDOW: int = 5
    CONSECUTIVE_FRAMES_TRIGGER: int = 3
    DEBOUNCE_SECONDS: float = 1.2

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
