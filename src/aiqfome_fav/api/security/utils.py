import os, secrets, hashlib, hmac

def generate_api_key() -> str:
    return secrets.token_urlsafe(32)  # ex.: Y1cb... seguro e curto

def hash_api_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode()).hexdigest()

def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a, b)