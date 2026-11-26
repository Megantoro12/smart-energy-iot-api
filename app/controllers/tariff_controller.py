from sqlalchemy.exc import IntegrityError
from app import db
from app.models.tariff import TariffConfig
from app.utils.response import api_response
from app.utils.validators import validate_required_fields, is_valid_number


def list_tariffs():
    items = TariffConfig.query.order_by(TariffConfig.id.asc()).all()
    return api_response(True, "Daftar tarif listrik berhasil diambil.", [t.to_dict() for t in items])


def create_tariff(data):
    errors = validate_required_fields(data, ["category_code", "rate_per_kwh"])
    if errors:
        return api_response(False, "Validasi input gagal.", errors=errors, status_code=400)

    if not is_valid_number(data["rate_per_kwh"], allow_zero=False):
        return api_response(
            False, "Validasi input gagal.", errors={"rate_per_kwh": "Harus angka > 0."}, status_code=400
        )

    tariff = TariffConfig(
        category_code=str(data["category_code"]).strip().upper(),
        rate_per_kwh=float(data["rate_per_kwh"]),
        description=data.get("description"),
    )
    try:
        db.session.add(tariff)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return api_response(
            False, "Kode golongan tarif sudah terdaftar.", errors={"category_code": "Duplikat."}, status_code=409
        )

    return api_response(True, "Tarif listrik berhasil ditambahkan.", tariff.to_dict(), status_code=201)