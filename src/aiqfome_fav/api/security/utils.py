import os, secrets, hashlib, hmac
import uuid

def generate_api_key() -> str:
    return str(uuid.uuid4())  # ex.: Y1cb... seguro e curto
