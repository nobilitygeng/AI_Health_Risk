"""
backend/routes/history.py

Endpoint riwayat prediksi milik user yang sedang login.
Frontend memakai ini untuk menampilkan dashboard/history
(Model Contract v1.0 bagian 18).
"""

from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user

from backend.models.prediction_history import PredictionHistory

history_bp = Blueprint("history", __name__, url_prefix="/api/history")

_VALID_DISEASES = ("diabetes", "hypertension", "heart", "obesity")


@history_bp.route("", methods=["GET"])
@login_required
def get_history():
    query = PredictionHistory.query.filter_by(user_id=current_user.id)

    disease = request.args.get("disease")
    if disease:
        if disease not in _VALID_DISEASES:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": {
                            "code": "VALIDATION_ERROR",
                            "message": "Nilai disease tidak valid.",
                            "fields": ["disease"],
                        },
                    }
                ),
                400,
            )
        query = query.filter_by(disease=disease)

    records = query.order_by(PredictionHistory.created_at.desc()).all()

    return (
        jsonify({"success": True, "history": [record.to_dict() for record in records]}),
        200,
    )


@history_bp.route("/<int:history_id>", methods=["DELETE"])
@login_required
def delete_history_item(history_id: int):
    from extensions import db

    record = PredictionHistory.query.filter_by(
        id=history_id, user_id=current_user.id
    ).first()

    if record is None:
        return (
            jsonify(
                {
                    "success": False,
                    "error": {"code": "NOT_FOUND", "message": "Riwayat tidak ditemukan."},
                }
            ),
            404,
        )

    db.session.delete(record)
    db.session.commit()
    return jsonify({"success": True}), 200
