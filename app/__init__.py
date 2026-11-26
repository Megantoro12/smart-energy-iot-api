import sqlite3
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import event
from sqlalchemy.engine import Engine

from app.config import Config
from app.utils.response import api_response

db = SQLAlchemy()
migrate = Migrate()


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models agar terdaftar di SQLAlchemy metadata
    from app.models import tariff, room, smart_meter, power_reading, overload_alert  # noqa: F401
    from app.routes.api import api_bp

    app.register_blueprint(api_bp, url_prefix="/api/v1")

    @app.route("/", methods=["GET"])
    def index():
        return api_response(
            True,
            "Smart Energy & Power Consumption Monitoring IoT REST API v1.0",
            {"docs": "/api/v1/health"},
        )

    @app.errorhandler(404)
    def handle_404(err):
        return api_response(False, "Endpoint atau resource tidak ditemukan.", status_code=404)

    @app.errorhandler(405)
    def handle_405(err):
        return api_response(False, "HTTP method tidak diizinkan.", status_code=405)

    @app.errorhandler(500)
    def handle_500(err):
        db.session.rollback()
        return api_response(False, "Terjadi kesalahan internal pada server.", status_code=500)

    return app