import os
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

APP_ENV = os.getenv("APP_ENV", "vulnerable").lower()
JWT_ALGORITHM = "HS256"

if APP_ENV not in ("vulnerable", "secure"):
    raise RuntimeError("APP_ENV must be vulnerable or secure")

# Weak key is intentionally retained ONLY for the local vulnerable lab.
if APP_ENV == "vulnerable":
    JWT_SECRET = os.getenv("JWT_SECRET", "123456")
else:
    JWT_SECRET = os.getenv("JWT_SECRET")
    if not JWT_SECRET or len(JWT_SECRET) < 32:
        raise RuntimeError("A strong JWT_SECRET (at least 32 characters) is required")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def create_access_token(user_id: int) -> str:
    payload = {"sub": str(user_id)}

    if APP_ENV == "secure":
        payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=30)

    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    options = {}
    if APP_ENV == "secure":
        options["require"] = ["sub", "exp"]

    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[JWT_ALGORITHM],
        options=options
    )
