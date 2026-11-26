from app import db
from app.models.overload_alert import OverloadAlert
from app.utils.response import api_response


def list_alerts(args):
    query = OverloadAlert.query
    severity = args.get("severity")
    if severity:
        query = query.filter(OverloadAlert.severity == severity.lower())

    resolved = args.get("is_resolved")
    if resolved is not None:
        if resolved.lower() == "true":
            query = query.filter(OverloadAlert.is_resolved.is_(True))
        elif resolved.lower() == "false":
            query = query.filter(OverloadAlert.is_resolved.is_(False))

    alerts = query.order_by(OverloadAlert.created_at.desc()).all()
    return api_response(True, "Daftar overload alert berhasil diambil.", [a.to_dict() for a in alerts])


def resolve_alert(alert_id):
    alert = db.session.get(OverloadAlert, alert_id)
    if not alert:
        return api_response(False, f"Alert dengan id {alert_id} tidak ditemukan.", status_code=404)

    alert.is_resolved = True
    db.session.commit()
    return api_response(True, "Alert berhasil ditandai selesai (resolved).", alert.to_dict())