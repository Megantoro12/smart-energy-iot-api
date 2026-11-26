from flask import Blueprint, request
from app.controllers import tariff_controller

tariff_bp = Blueprint("tariffs", __name__)


@tariff_bp.route("", methods=["GET"])
def get_all():
    return tariff_controller.list_tariffs()


@tariff_bp.route("", methods=["POST"])
def create():
    return tariff_controller.create_tariff(request.get_json(silent=True))