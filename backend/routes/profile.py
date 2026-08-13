"""
backend/routes/profile.py

Endpoint profil user yang sedang login. Hanya mengelola data akun
dasar (username, email) - tidak menyentuh model ML.
"""

from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user

from extensions import db
from backend.models.user import User

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")


@profile_bp.route("", methods=["GET"])
@login_required
def get_profile():
    return jsonify({"success": True, "user": current_user.to_dict()}), 200


@profile_bp.route("", methods=["PUT"])
@login_required
def update_profile():
    payload = request.get_json(silent=True) or {}
    fields = []

    new_username = payload.get("username")
    new_email = payload.get("email")

    if new_username:
        existing = User.query.filter(
            User.username == new_username, User.id != current_user.id
        ).first()
        if existing:
            fields.append("username")
        else:
            current_user.username = new_username.strip()

    if new_email:
        existing = User.query.filter(
            User.email == new_email, User.id != current_user.id
        ).first()
        if existing:
            fields.append("email")
        else:
            current_user.email = new_email.strip().lower()

    if fields:
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": "Username atau email sudah digunakan.",
                        "fields": fields,
                    },
                }
            ),
            400,
        )

    db.session.commit()
    return jsonify({"success": True, "user": current_user.to_dict()}), 200
