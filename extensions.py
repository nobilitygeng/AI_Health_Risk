"""
extensions.py

Instance ekstensi Flask dibuat di sini (belum di-bind ke app) supaya
routes/, models/, services/ bisa mengimpornya tanpa circular import.
Binding ke app dilakukan di app.py lewat init_app().
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


