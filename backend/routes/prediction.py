"""
backend/routes/prediction.py

4 endpoint sesuai Model Contract v1.0 bagian 3:
POST /api/predict/diabetes
POST /api/predict/hypertension
POST /api/predict/heart
POST /api/predict/obesity

Alur tiap endpoint:
payload JSON -> validate_prediction_input() -> run_prediction()
-> build_recommendation() -> simpan PredictionHistory -> response JSON
"""

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user

from extensions import db
from backend.services.model_service import model_registry
from backend.services.prediction_service import run_prediction, ModelPredictionError
from backend.services.recommendation_service import build_recommendation
from backend.utils.validators import validate_prediction_input, ValidationError
from backend.models.prediction_history import PredictionHistory

prediction_bp = Blueprint("prediction", __name__, url_prefix="/api/predict")

_VALID_DISEASES = ("diabetes", "hypertension", "heart", "obesity")


def _handle_predict(disease: str):
    if disease not in _VALID_DISEASES:
        return (
            jsonify(
                {
                    "success": False,
                    "error": {"code": "NOT_FOUND", "message": "Endpoint tidak ditemukan."},
                }
            ),
            404,
        )

    payload = request.get_json(silent=True)

    try:
        numerical = model_registry.get_numerical_features(disease)
        categorical = model_registry.get_categorical_features(disease)
        cleaned_input = validate_prediction_input(payload, numerical, categorical)
    except ValidationError as exc:
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": exc.message,
                        "fields": exc.fields,
                    },
                }
            ),
            400,
        )

    try:
        result = run_prediction(
            disease, cleaned_input, current_app.config["RISK_THRESHOLDS"]
        )
    except ModelPredictionError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "MODEL_ERROR",
                        "message": "Model gagal melakukan prediksi.",
                    },
                }
            ),
            500,
        )

    recommendation = build_recommendation(
        disease=result["disease"],
        prediction=result["prediction"],
        label=result["label"],
        risk_level=result["risk_level"],
    )

    # Simpan riwayat hanya jika user sudah login. Jika belum login, tetap
    # kembalikan hasil prediksi tanpa menyimpan history (feature dasar
    # prediksi harus tetap bisa dipakai tanpa autentikasi, sesuai contract
    # yang tidak mensyaratkan login untuk endpoint /api/predict/*).
    if current_user.is_authenticated:
        history = PredictionHistory(
            user_id=current_user.id,
            disease=result["disease"],
            prediction=result["prediction"],
            label=result["label"],
            probability=result["probability"],
            risk_level=result["risk_level"],
            recommendation=recommendation,
        )
        db.session.add(history)
        db.session.commit()

    return (
        jsonify(
            {
                "success": True,
                "disease": result["disease"],
                "prediction": result["prediction"],
                "label": result["label"],
                "probability": result["probability"],
                "risk_level": result["risk_level"],
                "recommendation": recommendation,
            }
        ),
        200,
    )


@prediction_bp.route("/diabetes", methods=["POST"])
def predict_diabetes():
    return _handle_predict("diabetes")


@prediction_bp.route("/hypertension", methods=["POST"])
def predict_hypertension():
    return _handle_predict("hypertension")


@prediction_bp.route("/heart", methods=["POST"])
def predict_heart():
    return _handle_predict("heart")


@prediction_bp.route("/obesity", methods=["POST"])
def predict_obesity():
    return _handle_predict("obesity")
