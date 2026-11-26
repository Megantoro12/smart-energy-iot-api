from app import db


class TariffConfig(db.Model):
    __tablename__ = "tariff_configs"

    id = db.Column(db.Integer, primary_key=True)
    category_code = db.Column(db.String(50), unique=True, nullable=False)
    rate_per_kwh = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200), nullable=True)

    rooms = db.relationship("Room", backref="tariff", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "category_code": self.category_code,
            "rate_per_kwh": self.rate_per_kwh,
            "description": self.description,
        }