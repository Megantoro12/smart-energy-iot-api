from flask import Blueprint, request
from app.controllers import reading_controller

reading_bp = Blueprint("readings", __name__)


@reading_bp.route("", methods=["GET"])
def get_all():
    return reading_controller.list_readings(request.args)


@reading_bp.route("", methods=["POST"])
def create():
    token = request.headers.get("X-Device-Token")
    return reading_controller.ingest_reading(request.get_json(silent=True), token)