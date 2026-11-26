import hashlib
import secrets


def hash_device_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_device_token() -> str:
    return f"token_meter_{secrets.token_hex(12)}"


def verify_device_token(raw_token: str, stored_hash: str) -> bool:
    if not raw_token or not stored_hash:
        return False
    return secrets.compare_digest(hash_device_token(raw_token), stored_hash)