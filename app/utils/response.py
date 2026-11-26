from flask import jsonify


def api_response(success=True, message="OK", data=None, errors=None, meta=None, status_code=200):
    payload = {
        "success": success,
        "message": message,
        "data": data,
        "errors": errors,
        "meta": meta,
    }
    return jsonify(payload), status_code