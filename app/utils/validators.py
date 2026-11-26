def validate_required_fields(data: dict, required_fields: list) -> dict:
    if not isinstance(data, dict):
        return {"payload": "Request body harus berupa JSON object yang valid."}
    errors = {}
    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            errors[field] = f"Field '{field}' wajib diisi."
    return errors


def is_valid_number(value, allow_zero=True) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    return value >= 0 if allow_zero else value > 0