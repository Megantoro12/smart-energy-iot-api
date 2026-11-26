from flask import Blueprint, request
from app.controllers import room_controller

room_bp = Blueprint("rooms", __name__)


@room_bp.route("", methods=["GET"])
def get_all():
    return room_controller.list_rooms(request.args)


@room_bp.route("", methods=["POST"])
def create():
    return room_controller.create_room(request.get_json(silent=True))


@room_bp.route("/<int:room_id>", methods=["GET"])
def get_one(room_id):
    return room_controller.get_room(room_id)


@room_bp.route("/<int:room_id>", methods=["PUT"])
def update(room_id):
    return room_controller.update_room(room_id, request.get_json(silent=True))


@room_bp.route("/<int:room_id>", methods=["DELETE"])
def delete(room_id):
    return room_controller.delete_room(room_id)