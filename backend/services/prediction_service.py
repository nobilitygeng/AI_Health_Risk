"""
backend/services/prediction_service.py

Menjalankan prediksi model dan menghitung risk_level.

PENTING (Model Contract v1.0 bagian 5 & 10):
- prediction & probability berasal dari model.predict() / predict_proba().
- risk_level BUKAN bagian dari model ML - dihitung backend dari probability
  memakai threshold yang disepakati di Model Contract (config.RISK_THRESHOLDS).
- Tidak ada preprocessing manual (OneHotEncoder/Imputer/Scaling) di sini;
  itu semua sudah ada di dalam Pipeline model .pkl.
"""

import logging

import pandas as pd

from backend.services.model_service import model_registry

logger = logging.getLogger(__name__)


class ModelPredictionError(Exception):
    """Dilempar saat model gagal melakukan prediksi (-> HTTP 500, MODEL_ERROR)."""


# --------------------------------------------------------------------------
# [ML INTEGRATION ISSUE] heart_metadata.json TIDAK memiliki key
# "label_mapping", padahal Model Contract v1.0 bagian 8 mendokumentasikan
# secara eksplisit: 0 = "Risiko lebih rendah", 1 = "Risiko lebih tinggi".
# Fallback di bawah dipakai HANYA jika metadata tidak menyediakan
# label_mapping-nya sendiri, dan HARUS dihapus begitu Hafiz memperbarui
# heart_metadata.json dengan label_mapping yang sah.
# --------------------------------------------------------------------------
_HEART_LABEL_FALLBACK = {"0": "Risiko lebih rendah", "1": "Risiko lebih tinggi"}


def compute_risk_level(probability: float, thresholds: dict) -> str:
    if probability < thresholds["low_max"]:
        return "low"
    if probability < thresholds["medium_max"]:
        return "medium"
    return "high"


def run_prediction(disease: str, cleaned_input: dict, risk_thresholds: dict) -> dict:
    """
    cleaned_input: dict hasil validate_prediction_input() (sudah lolos validasi).
    Return dict siap dipakai sebagai response 'success' (tanpa recommendation).
    """
    try:
        model = model_registry.get_model(disease)
        feature_order = model_registry.get_features(disease)
        label_mapping = model_registry.get_label_mapping(disease)

        # Susun DataFrame 1 baris dengan urutan kolom PERSIS seperti training,
        # supaya ColumnTransformer di dalam Pipeline memetakan kolom dengan benar.
        row = {feature: cleaned_input[feature] for feature in feature_order}
        X = pd.DataFrame([row], columns=feature_order)

        prediction_raw = model.predict(X)[0]
        proba_all = model.predict_proba(X)[0]

        # Probability risiko harus mengacu ke kelas positif (1),
        # bukan kelas yang kebetulan diprediksi.
        if 1 in model.classes_:
            class_index = list(model.classes_).index(1)
            probability = float(proba_all[class_index])
        else:
            # Untuk model multiclass seperti obesity, gunakan
            # probability dari kelas yang diprediksi.
            class_index = list(model.classes_).index(prediction_raw)
            probability = float(proba_all[class_index])
        print("DIABETES PROBABILITY:", probability)

        if isinstance(prediction_raw, str):
            # [ML INTEGRATION ISSUE] obesity_model.pkl classes_ berupa string
            # label langsung ("Normal weight", dst), bukan integer 0-3 seperti
            # yang diasumsikan label_mapping di obesity_metadata.json.
            # Backend meng-derive kembali integer code-nya dari label_mapping
            # (reverse lookup) supaya field "prediction" tetap integer sesuai
            # Model Contract v1.0 bagian 5. Idealnya Hafiz menyamakan tipe
            # target training dengan label_mapping di metadata.
            label = prediction_raw
            reverse_map = {v: int(k) for k, v in label_mapping.items()}
            if label not in reverse_map:
                raise ModelPredictionError(
                    f"Label '{label}' hasil model tidak ada di label_mapping metadata."
                )
            prediction_int = reverse_map[label]
        else:
            prediction_int = int(prediction_raw)
            effective_label_mapping = label_mapping or (
                _HEART_LABEL_FALLBACK if disease == "heart" else {}
            )
            if disease == "heart" and not label_mapping:
                logger.warning(
                    "[ML INTEGRATION ISSUE] heart_metadata.json tidak punya "
                    "label_mapping, memakai fallback dari Model Contract v1.0."
                )
            label = effective_label_mapping.get(str(prediction_int), str(prediction_int))

        risk_level = compute_risk_level(probability, risk_thresholds)

        return {
            "disease": disease,
            "prediction": prediction_int,
            "label": label,
            "probability": round(probability, 4),
            "risk_level": risk_level,
        }
    except (KeyError, ValueError, TypeError) as exc:
        raise ModelPredictionError(str(exc)) from exc
