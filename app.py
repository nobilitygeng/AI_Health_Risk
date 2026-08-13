"""
app.py

Entry point AI Health Risk backend.

Urutan startup:
1. create_app() -> load config
2. init extensions (db, login_manager)
3. load 4 model .pkl + metadata.json SEKALI (model_registry.load_all)
4. register blueprint (auth, prediction, history, profile)
5. register error handler global
"""
from backend.models.user import User
from backend.models.prediction_history import PredictionHistory
import os
import logging

from flask import Flask, jsonify

from config import config_by_name
from extensions import db, login_manager
from backend.services.model_service import model_registry


def create_app(config_name: str = None) -> Flask:
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    logging.basicConfig(level=logging.INFO)

    # --- Extensions ---
    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.unauthorized_handler
    def unauthorized():
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "AUTH_REQUIRED",
                        "message": "Silakan login terlebih dahulu."
                    },
                }
            ),
            401,
        )

    # --- Load model & create database tables ---
    with app.app_context():
        # Import model agar SQLAlchemy mengenali semua tabel
        from backend.models.user import User
        from backend.models.prediction_history import PredictionHistory

        # Buat tabel jika belum ada
        with app.app_context():
         db.create_all()

        if not model_registry.loaded:
            model_registry.load_all(
                app.config["MODEL_FILES"],
                app.config["METADATA_FILES"]
            )
        # db.create_all()

        # if not model_registry.loaded:
        #     model_registry.load_all(
        #         app.config["MODEL_FILES"],
        #         app.config["METADATA_FILES"]
        #     )
    # # --- Extensions ---
    # db.init_app(app)
    # login_manager.init_app(app)

    # # flask-login default-nya redirect ke login_view kalau belum login.
    # # API ini JSON-only, jadi override supaya balikin 401 JSON, bukan redirect.
    # @login_manager.unauthorized_handler
    # def unauthorized():
    #     return (
    #         jsonify(
    #             {
    #                 "success": False,
    #                 "error": {"code": "AUTH_REQUIRED", "message": "Silakan login terlebih dahulu."},
    #             }
    #         ),
    #         401,
    #     )

    # # --- Load model saat startup (bukan per-request) ---
    
    # with app.app_context():
    #     db.create_all()
    #     if not model_registry.loaded:
    #         model_registry.load_all(
    #             app.config["MODEL_FILES"], app.config["METADATA_FILES"]
    #         )

    # --- Blueprints ---
    from backend.routes.auth import auth_bp
    from backend.routes.prediction import prediction_bp
    from backend.routes.history import history_bp
    from backend.routes.profile import profile_bp
    from backend.routes.frontend import frontend_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(frontend_bp)

    # --- Error handlers global (Model Contract v1.0 bagian 16) ---
    @app.errorhandler(404)
    def not_found(_error):
        return (
            jsonify(
                {
                    "success": False,
                    "error": {"code": "NOT_FOUND", "message": "Endpoint tidak ditemukan."},
                }
            ),
            404,
        )

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return (
            jsonify(
                {
                    "success": False,
                    "error": {
                        "code": "INTERNAL_ERROR",
                        "message": "Terjadi kesalahan pada server.",
                    },
                }
            ),
            500,
        )

    @app.errorhandler(400)
    def bad_request(_error):
        return (
            jsonify(
                {
                    "success": False,
                    "error": {"code": "VALIDATION_ERROR", "message": "Input tidak valid."},
                }
            ),
            400,
        )

    @app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({"success": True, "status": "ok", "models_loaded": model_registry.loaded})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=app.config.get("DEBUG", False))
