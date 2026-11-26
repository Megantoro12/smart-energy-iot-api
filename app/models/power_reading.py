from datetime import datetime, timezone
from app import db


def utc_now():
    return datetime.now(timezone.utc)


class PowerReading(db.Model):
    __tablename__ = "power_readings"

    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.Integer, db.ForeignKey("smart_meters.id"), nullable=False)
    voltage = db.Column(db.Float, nullable=False)
    current = db.Column(db.Float, nullable=False)
    power_watt = db.Column(db.Float, nullable=False)
    energy_kwh = db.Column(db.Float, nullable=False)
    estimated_cost = db.Column(db.Float, nullable=False)
    recorded_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    alert = db.relationship("OverloadAlert", backref="reading", uselist=False, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "meter_id": self.meter_id,
            "device_serial": self.meter.device_serial if self.meter else None,
            "voltage": self.voltage,
            "current": self.current,
            "power_watt": self.power_watt,
            "energy_kwh": self.energy_kwh,
            "estimated_cost": round(self.estimated_cost, 2),
            "recorded_at": self.recorded_at.isoformat(),
        }