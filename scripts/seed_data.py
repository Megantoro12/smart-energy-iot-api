import os
import sys

# Tambahkan folder utama proyek (root) ke jalur pencarian Python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app, db
from app.models.tariff import TariffConfig
from app.models.room import Room
from app.models.smart_meter import SmartMeter
from app.models.power_reading import PowerReading
from app.models.overload_alert import OverloadAlert
from app.utils.security import hash_device_token

app = create_app()


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Database dan 5 tabel berhasil diinisialisasi.")

        # 1. Tariffs
        t1 = TariffConfig(category_code="R1-1300VA", rate_per_kwh=1444.70, description="Tarif Rumah Tangga / Kos 1300 VA")
        t2 = TariffConfig(category_code="B2-6600VA", rate_per_kwh=1699.53, description="Tarif Bisnis / Lab Kampus")
        db.session.add_all([t1, t2])
        db.session.flush()

        # 2. Rooms
        r1 = Room(tariff_id=t1.id, room_code="KOS-A01", name="Kamar A01 (AC + PC)", floor=1, max_power_watt=1300.0)
        r2 = Room(tariff_id=t1.id, room_code="KOS-A02", name="Kamar A02 (Standar)", floor=1, max_power_watt=900.0)
        r3 = Room(tariff_id=t2.id, room_code="LAB-IOT", name="Lab IoT & Sistem Tertanam", floor=2, max_power_watt=4400.0)
        db.session.add_all([r1, r2, r3])
        db.session.flush()

        # 3. Smart Meters
        tok1 = "token_meter_a01_secret_alpha"
        tok2 = "token_meter_a02_secret_beta"
        tok3 = "token_meter_lab01_secret_gamma"

        m1 = SmartMeter(room_id=r1.id, device_serial="PZEM-KOS-A01", token_hash=hash_device_token(tok1), status="active")
        m2 = SmartMeter(room_id=r2.id, device_serial="PZEM-KOS-A02", token_hash=hash_device_token(tok2), status="active")
        m3 = SmartMeter(room_id=r3.id, device_serial="PZEM-LAB-001", token_hash=hash_device_token(tok3), status="maintenance")
        db.session.add_all([m1, m2, m3])
        db.session.flush()

        # 4. Power Readings
        p1 = PowerReading(meter_id=m1.id, voltage=221.0, current=2.0, power_watt=442.0, energy_kwh=10.0, estimated_cost=14447.0)
        p2 = PowerReading(meter_id=m1.id, voltage=217.5, current=6.4, power_watt=1392.0, energy_kwh=12.0, estimated_cost=17336.4)
        p3 = PowerReading(meter_id=m2.id, voltage=222.0, current=1.1, power_watt=244.2, energy_kwh=5.0, estimated_cost=7223.5)
        p4 = PowerReading(meter_id=m3.id, voltage=220.5, current=8.5, power_watt=1874.25, energy_kwh=30.0, estimated_cost=50985.9)
        db.session.add_all([p1, p2, p3, p4])
        db.session.flush()

        # 5. Overload Alerts
        a1 = OverloadAlert(
            meter_id=m1.id,
            reading_id=p2.id,
            severity="critical",
            message="[PZEM-KOS-A01 - KOS-A01] Daya terukur 1392.0W melebihi batas kapasitas 1300.0W",
            is_resolved=False,
        )
        db.session.add(a1)
        db.session.commit()

        print("Ready Test Smart Meter Tokens:")
        print(f"   [PZEM-KOS-A01] X-Device-Token: {tok1}")
        print(f"   [PZEM-KOS-A02] X-Device-Token: {tok2}")
        print(f"   [PZEM-LAB-001] X-Device-Token: {tok3}")


if __name__ == "__main__":
    seed()