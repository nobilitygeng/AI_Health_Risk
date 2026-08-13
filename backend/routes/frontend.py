"""
backend/routes/frontend.py

Route HTML (bukan JSON) untuk merender template Jinja2 di templates/.
File ini TIDAK menyentuh blueprint /api/* yang sudah ada (auth, prediction,
history, profile) - murni menambahkan halaman yang memakainya lewat fetch().

Sebelum ini ditambahkan, app.py hanya mendaftarkan blueprint JSON sehingga
tidak ada satupun halaman (templates/*.html) yang benar-benar bisa diakses
lewat browser. Blueprint ini mengisi kekosongan itu.

Halaman yang butuh login (dashboard, riwayat, profil) dicek manual dengan
current_user.is_authenticated lalu redirect ke /login - TIDAK memakai
@login_required, supaya tidak memicu login_manager.unauthorized_handler
punya app.py yang sengaja didesain untuk selalu balas JSON 401 (dipakai
oleh endpoint /api/*, bukan untuk halaman HTML).
"""

from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

frontend_bp = Blueprint("frontend", __name__)

_HEALTH_FORMS = ("diabetes", "hypertension", "heart", "obesity")


@frontend_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("frontend.dashboard_page"))
    return redirect(url_for("frontend.login_page"))


@frontend_bp.route("/login")
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for("frontend.dashboard_page"))
    return render_template("login.html")


@frontend_bp.route("/register")
def register_page():
    if current_user.is_authenticated:
        return redirect(url_for("frontend.dashboard_page"))
    return render_template("register.html")


@frontend_bp.route("/dashboard")
def dashboard_page():
    if not current_user.is_authenticated:
        return redirect(url_for("frontend.login_page"))
    return render_template("dashboard.html")


@frontend_bp.route("/health")
def health_index():
    # Prediksi tetap bisa dipakai tanpa login (lihat prediction.py), jadi
    # halaman pemilihan jenis pemeriksaan ini publik juga.
    return render_template("health/index.html")


@frontend_bp.route("/health/<disease>")
def health_form(disease):
    if disease not in _HEALTH_FORMS:
        return render_template("health/index.html"), 404
    return render_template(f"health/{disease}.html")


@frontend_bp.route("/result")
def result_page():
    return render_template("result.html")


@frontend_bp.route("/history")
def history_page():
    if not current_user.is_authenticated:
        return redirect(url_for("frontend.login_page"))
    return render_template("history.html")


@frontend_bp.route("/profile")
def profile_page():
    if not current_user.is_authenticated:
        return redirect(url_for("frontend.login_page"))
    return render_template("profile.html")
