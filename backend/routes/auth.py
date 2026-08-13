"""
backend/routes/auth.py

Register / Login / Logout menggunakan Flask-Login.
Password di-hash lewat User.set_password() (werkzeug), tidak pernah
disimpan plaintext.
"""

from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from extensions import db
from backend.models.user import User
from backend.utils.validators import validate_register_input, validate_login_input, ValidationError

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    payload = request.get_json(silent=True)
    try:
        validate_register_input(payload or {})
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

    username = payload["username"].strip()
    email = payload["email"].strip().lower()

    if User.query.filter((User.username == username) | (User.email == email)).first():
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": "Username atau email sudah terdaftar.",
                        "fields": ["username", "email"],
                    },
                }
            ),
            400,
        )

    user = User(username=username, email=email)
    user.set_password(payload["password"])
    db.session.add(user)
    db.session.commit()

    return jsonify({"success": True, "user": user.to_dict()}), 200


@auth_bp.route("/login", methods=["POST"])
def login():
    payload = request.get_json(silent=True)
    try:
        validate_login_input(payload or {})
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

    user = User.query.filter_by(username=payload["username"]).first()
    if user is None or not user.check_password(payload["password"]):
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "AUTH_ERROR",
                        "message": "Username atau password salah.",
                    },
                }
            ),
            401,
        )

    login_user(user)
    return jsonify({"success": True, "user": user.to_dict()}), 200


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"success": True}), 200


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"success": True, "user": current_user.to_dict()}), 200
