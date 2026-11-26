from sqlalchemy.exc import IntegrityError
from app import db
from app.models.tariff import TariffConfig
from app.models.room import Room
from app.utils.response import api_response
from app.utils.validators import validate_required_fields, is_valid_number


def list_rooms(args):
    query = Room.query
    search = args.get("q")
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(db.or_(Room.name.ilike(pattern), Room.room_code.ilike(pattern)))

    rooms = query.order_by(Room.id.asc()).all()
    return api_response(True, "Daftar ruangan berhasil diambil.", [r.to_dict() for r in rooms])


def get_room(room_id):
    room = db.session.get(Room, room_id)
    if not room:
        return api_response(False, f"Ruangan dengan id {room_id} tidak ditemukan.", status_code=404)
    data = room.to_dict()
    data["meters"] = [m.to_dict() for m in room.meters]
    return api_response(True, "Detail ruangan berhasil diambil.", data)


def create_room(data):
    errors = validate_required_fields(data, ["tariff_id", "room_code", "name", "max_power_watt"])
    if errors:
        return api_response(False, "Validasi input gagal.", errors=errors, status_code=400)

    tariff = db.session.get(TariffConfig, data["tariff_id"])
    if not tariff:
        return api_response(False, "tariff_id tidak ditemukan.", status_code=404)

    if not is_valid_number(data["max_power_watt"], allow_zero=False):
        return api_response(
            False, "Validasi input gagal.", errors={"max_power_watt": "Harus angka > 0."}, status_code=400
        )

    room = Room(
        tariff_id=tariff.id,
        room_code=str(data["room_code"]).strip().upper(),
        name=str(data["name"]).strip(),
        floor=int(data.get("floor", 1)),
        max_power_watt=float(data["max_power_watt"]),
    )
    try:
        db.session.add(room)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return api_response(False, "room_code sudah terdaftar.", errors={"room_code": "Duplikat."}, status_code=409)

    return api_response(True, "Ruangan berhasil ditambahkan.", room.to_dict(), status_code=201)


def update_room(room_id, data):
    room = db.session.get(Room, room_id)
    if not room:
        return api_response(False, f"Ruangan dengan id {room_id} tidak ditemukan.", status_code=404)

    if not isinstance(data, dict) or not data:
        return api_response(False, "Request body JSON tidak boleh kosong.", status_code=400)

    if "name" in data and data["name"]:
        room.name = str(data["name"]).strip()
    if "max_power_watt" in data:
        if not is_valid_number(data["max_power_watt"], allow_zero=False):
            return api_response(
                False, "Validasi input gagal.", errors={"max_power_watt": "Harus angka > 0."}, status_code=400
            )
        room.max_power_watt = float(data["max_power_watt"])
    if "tariff_id" in data:
        tariff = db.session.get(TariffConfig, data["tariff_id"])
        if not tariff:
            return api_response(False, "tariff_id tidak ditemukan.", status_code=404)
        room.tariff_id = tariff.id

    db.session.commit()
    return api_response(True, "Data ruangan berhasil diperbarui.", room.to_dict())


def delete_room(room_id):
    room = db.session.get(Room, room_id)
    if not room:
        return api_response(False, f"Ruangan dengan id {room_id} tidak ditemukan.", status_code=404)

    db.session.delete(room)
    db.session.commit()
    return api_response(True, f"Ruangan {room.room_code} berhasil dihapus.")