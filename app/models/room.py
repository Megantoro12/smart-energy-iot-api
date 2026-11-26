from app import db


class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    tariff_id = db.Column(db.Integer, db.ForeignKey("tariff_configs.id"), nullable=False)
    room_code = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    floor = db.Column(db.Integer, nullable=False, default=1)
    max_power_watt = db.Column(db.Float, nullable=False)

    meters = db.relationship("SmartMeter", backref="room", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "tariff_id": self.tariff_id,
            "tariff_category": self.tariff.category_code if self.tariff else None,
            "rate_per_kwh": self.tariff.rate_per_kwh if self.tariff else None,
            "room_code": self.room_code,
            "name": self.name,
            "floor": self.floor,
            "max_power_watt": self.max_power_watt,
        }