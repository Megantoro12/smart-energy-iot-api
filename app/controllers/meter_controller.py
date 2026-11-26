from sqlalchemy.exc import IntegrityError
from app import db
from app.models.room import Room
from app.models.smart_meter import SmartMeter
from app.utils.response import api_response
from app.utils.validators import validate_required_fields
from app.utils.security import generate_device_token, hash_device_token

VALID_STATUSES = {"active", "offline", "maintenance"}


def list_meters(args):
    query = SmartMeter.query
    status = args.get("status")
    if status:
        query = query.filter(SmartMeter.status == status.lower())

    meters = query.order_by(SmartMeter.id.asc()).all()
    return api_response(True, "Daftar smart meter berhasil diambil.", [m.to_dict() for m in meters])


def create_meter(data):
    errors = validate_required_fields(data, ["room_id", "device_serial"])
    if errors:
        return api_response(False, "Validasi input gagal.", errors=errors, status_code=400)

    room = db.session.get(Room, data["room_id"])
    if not room:
        return api_response(False, "room_id tidak ditemukan.", status_code=404)

    status = str(data.get("status", "active")).lower()
    if status not in VALID_STATUSES:
        return api_response(
            False, "Status perangkat tidak valid.", errors={"status": f"Gunakan: {list(VALID_STATUSES)}"}, status_code=400
        )

    raw_token = data.get("device_token") or generate_device_token()
    meter = SmartMeter(
        room_id=room.id,
        device_serial=str(data["device_serial"]).strip().upper(),
        token_hash=hash_device_token(raw_token),
        firmware_version=str(data.get("firmware_version", "v1.0.0")).strip(),
        status=status,
    )
    try:
        db.session.add(meter)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return api_response(
            False, "device_serial sudah terdaftar.", errors={"device_serial": "Duplikat."}, status_code=409
        )

    result = meter.to_dict()
    result["x_device_token"] = raw_token  # Ditampilkan sekali saat registrasi
    return api_response(True, "Smart meter berhasil didaftarkan.", result, status_code=201)