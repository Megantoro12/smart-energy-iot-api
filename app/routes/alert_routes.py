from flask import Blueprint, request
from app.controllers import alert_controller

alert_bp = Blueprint("alerts", __name__)


@alert_bp.route("", methods=["GET"])
def get_all():
    return alert_controller.list_alerts(request.args)


@alert_bp.route("/<int:alert_id>/resolve", methods=["PATCH"])
def resolve(alert_id):
    return alert_controller.resolve_alert(alert_id)