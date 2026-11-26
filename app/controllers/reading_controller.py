from app import db
from app.models.smart_meter import SmartMeter, utc_now
from app.models.power_reading import PowerReading
from app.models.overload_alert import OverloadAlert
from app.utils.response import api_response
from app.utils.validators import validate_required_fields, is_valid_number
from app.utils.security import verify_device_token


def ingest_reading(data, device_token):
    if not device_token:
        return api_response(False, "Header X-Device-Token wajib disertakan.", status_code=401)

    errors = validate_required_fields(data, ["meter_id", "voltage", "current", "power_watt", "energy_kwh"])
    if errors:
        return api_response(False, "Validasi input gagal.", errors=errors, status_code=400)

    num_errors = {}
    for field in ["voltage", "current", "power_watt", "energy_kwh"]:
        if not is_valid_number(data[field], allow_zero=True):
            num_errors[field] = f"Nilai '{field}' harus angka dan tidak boleh negatif."
    if num_errors:
        return api_response(False, "Validasi input gagal.", errors=num_errors, status_code=400)

    meter = db.session.get(SmartMeter, data["meter_id"])
    if not meter:
        return api_response(False, "meter_id tidak ditemukan.", status_code=404)

    if not verify_device_token(device_token, meter.token_hash):
        return api_response(False, "Token perangkat tidak valid (Forbidden).", status_code=403)

    power_watt = float(data["power_watt"])
    energy_kwh = float(data["energy_kwh"])
    rate = meter.room.tariff.rate_per_kwh if (meter.room and meter.room.tariff) else 0.0
    estimated_cost = energy_kwh * rate

    reading = PowerReading(
        meter_id=meter.id,
        voltage=float(data["voltage"]),
        current=float(data["current"]),
        power_watt=power_watt,
        energy_kwh=energy_kwh,
        estimated_cost=estimated_cost,
    )
    meter.last_seen = utc_now()
    meter.status = "active"

    db.session.add(reading)
    db.session.flush()

    triggered_alert = None
    max_watt = meter.room.max_power_watt
    ratio = power_watt / max_watt if max_watt > 0 else 0

    if ratio >= 0.85:
        severity = "critical" if ratio > 1.0 else "warning"
        kondisi = "melebihi batas kapasitas" if ratio > 1.0 else "mendekati batas kapasitas (>=85%)"
        alert = OverloadAlert(
            meter_id=meter.id,
            reading_id=reading.id,
            severity=severity,
            message=f"[{meter.device_serial} - {meter.room.room_code}] Daya terukur {power_watt}W {kondisi} {max_watt}W",
        )
        db.session.add(alert)
        db.session.flush()
        triggered_alert = alert.to_dict()

    db.session.commit()

    payload = {
        "reading": reading.to_dict(),
        "alert_triggered": triggered_alert is not None,
        "alert": triggered_alert,
    }
    return api_response(True, "Data pembacaan daya berhasil direkam.", payload, status_code=201)

def list_readings(args):
    stmt = db.select(PowerReading)
    meter_id = args.get("meter_id", type=int)
    if meter_id:
        stmt = stmt.where(PowerReading.meter_id == meter_id)

    sort_order = args.get("sort", "desc").lower()
    if sort_order == "asc":
        stmt = stmt.order_by(PowerReading.recorded_at.asc())
    else:
        stmt = stmt.order_by(PowerReading.recorded_at.desc())

    page = max(args.get("page", 1, type=int), 1)
    per_page = min(max(args.get("per_page", 10, type=int), 1), 100)
    pagination = db.paginate(stmt, page=page, per_page=per_page, error_out=False)

    meta = {
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total_items": pagination.total,
        "total_pages": pagination.pages,
    }
    return api_response(
        True, "Riwayat pembacaan daya berhasil diambil.", [r.to_dict() for r in pagination.items], meta=meta
    )