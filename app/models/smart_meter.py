from datetime import datetime, timezone
from app import db


def utc_now():
    return datetime.now(timezone.utc)


class SmartMeter(db.Model):
    __tablename__ = "smart_meters"

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    device_serial = db.Column(db.String(60), unique=True, nullable=False)
    token_hash = db.Column(db.String(64), nullable=False)
    firmware_version = db.Column(db.String(20), nullable=False, default="v1.0.0")
    status = db.Column(db.String(20), nullable=False, default="active")
    last_seen = db.Column(db.DateTime, default=utc_now, nullable=False)

    readings = db.relationship("PowerReading", backref="meter", lazy=True, cascade="all, delete-orphan")
    alerts = db.relationship("OverloadAlert", backref="meter", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "room_id": self.room_id,
            "room_name": self.room.name if self.room else None,
            "device_serial": self.device_serial,
            "firmware_version": self.firmware_version,
            "status": self.status,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        }