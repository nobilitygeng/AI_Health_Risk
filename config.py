"""
config.py

Konfigurasi aplikasi Flask untuk AI Health Risk backend.
Sumber kebenaran nama feature/label ada di Model Contract v1.0 dan
file models/*_metadata.json — config.py TIDAK menyimpan nama feature.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    # Keamanan
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'health_risk.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Lokasi folder model & metadata (sesuai Model Contract v1.0 bagian 13)
    MODELS_DIR = BASE_DIR / "models"

    MODEL_FILES = {
        "diabetes": MODELS_DIR / "diabetes_model.pkl",
        "hypertension": MODELS_DIR / "hypertension_model.pkl",
        "heart": MODELS_DIR / "heart_model.pkl",
        "obesity": MODELS_DIR / "obesity_model.pkl",
    }

    METADATA_FILES = {
        "diabetes": MODELS_DIR / "diabetes_metadata.json",
        "hypertension": MODELS_DIR / "hypertension_metadata.json",
        "heart": MODELS_DIR / "heart_metadata.json",
        "obesity": MODELS_DIR / "obesity_metadata.json",
    }

    # Risk level threshold awal (Model Contract v1.0 bagian 10)
    # Business rule ini bisa diubah tim tanpa mengubah model.
    RISK_THRESHOLDS = {
        "low_max": 0.40,   # probability < 0.40 -> low
        "medium_max": 0.70,  # 0.40 <= probability < 0.70 -> medium
        # probability >= 0.70 -> high
    }


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
