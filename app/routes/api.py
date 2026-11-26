from flask import Blueprint
from app.utils.response import api_response
from app.routes.tariff_routes import tariff_bp
from app.routes.room_routes import room_bp
from app.routes.meter_routes import meter_bp
from app.routes.reading_routes import reading_bp
from app.routes.alert_routes import alert_bp

api_bp = Blueprint("api", __name__)


@api_bp.route("/health", methods=["GET"])
def health():
    return api_response(True, "API berjalan normal.", {"service": "Smart Energy IoT API", "version": "1.0.0"})


api_bp.register_blueprint(tariff_bp, url_prefix="/tariffs")
api_bp.register_blueprint(room_bp, url_prefix="/rooms")
api_bp.register_blueprint(meter_bp, url_prefix="/meters")
api_bp.register_blueprint(reading_bp, url_prefix="/readings")
api_bp.register_blueprint(alert_bp, url_prefix="/alerts")