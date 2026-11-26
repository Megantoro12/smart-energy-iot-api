from flask import Blueprint, request
from app.controllers import meter_controller

meter_bp = Blueprint("meters", __name__)


@meter_bp.route("", methods=["GET"])
def get_all():
    return meter_controller.list_meters(request.args)


@meter_bp.route("", methods=["POST"])
def create():
    return meter_controller.create_meter(request.get_json(silent=True))