from datetime import datetime, timezone
from app import db


def utc_now():
    return datetime.now(timezone.utc)


class OverloadAlert(db.Model):
    __tablename__ = "overload_alerts"

    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.Integer, db.ForeignKey("smart_meters.id"), nullable=False)
    reading_id = db.Column(db.Integer, db.ForeignKey("power_readings.id"), nullable=False)
    severity = db.Column(db.String(20), nullable=False)  # warning | critical
    message = db.Column(db.String(255), nullable=False)
    is_resolved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "meter_id": self.meter_id,
            "reading_id": self.reading_id,
            "severity": self.severity,
            "message": self.message,
            "is_resolved": self.is_resolved,
            "created_at": self.created_at.isoformat(),
        }