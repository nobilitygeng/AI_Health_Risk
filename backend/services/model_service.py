"""
backend/services/model_service.py

Bertanggung jawab HANYA untuk load model .pkl + metadata.json sekali
saat aplikasi dijalankan (Model Contract v1.0 bagian 13).

Tidak melakukan preprocessing manual (bagian 14) - Pipeline di dalam
.pkl sudah menangani preprocessing sendiri.

Nama feature/label TIDAK di-hardcode di sini; semua diambil dari
metadata.json masing-masing model supaya ML (Hafiz) tetap jadi single
source of truth.
"""

import json
import logging
from pathlib import Path

import joblib

logger = logging.getLogger(__name__)

DISEASES = ("diabetes", "hypertension", "heart", "obesity")


class ModelRegistry:
    """Menyimpan model + metadata yang sudah di-load di memori."""

    def __init__(self):
        self._models: dict = {}
        self._metadata: dict = {}
        self._loaded = False

    def load_all(self, model_files: dict, metadata_files: dict) -> None:
        for disease in DISEASES:
            model_path = Path(model_files[disease])
            metadata_path = Path(metadata_files[disease])

            if not model_path.exists():
                raise FileNotFoundError(f"Model file tidak ditemukan: {model_path}")
            if not metadata_path.exists():
                raise FileNotFoundError(f"Metadata file tidak ditemukan: {metadata_path}")

            self._models[disease] = joblib.load(model_path)

            with open(metadata_path, "r", encoding="utf-8") as f:
                self._metadata[disease] = json.load(f)

            logger.info("Model '%s' berhasil di-load dari %s", disease, model_path.name)

        self._loaded = True

    @property
    def loaded(self) -> bool:
        return self._loaded

    def get_model(self, disease: str):
        if disease not in self._models:
            raise KeyError(f"Model '{disease}' tidak dikenal atau belum di-load.")
        return self._models[disease]

    def get_metadata(self, disease: str) -> dict:
        if disease not in self._metadata:
            raise KeyError(f"Metadata '{disease}' tidak dikenal atau belum di-load.")
        return self._metadata[disease]

    def get_features(self, disease: str) -> list:
        """Urutan feature persis seperti di metadata.json (== urutan training)."""
        return list(self._metadata[disease]["features"])

    def get_numerical_features(self, disease: str) -> list:
        return list(self._metadata[disease].get("numerical_features", []))

    def get_categorical_features(self, disease: str) -> list:
        return list(self._metadata[disease].get("categorical_features", []))

    def get_label_mapping(self, disease: str) -> dict:
        """dict dengan key string, mis. {"0": "Tidak Diabetes", "1": "Diabetes"}"""
        return dict(self._metadata[disease].get("label_mapping", {}))


# Singleton yang dipakai seluruh aplikasi (di-load di app.py saat startup)
model_registry = ModelRegistry()
