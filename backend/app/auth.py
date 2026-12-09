import secrets
import hashlib
from fastapi import Header, HTTPException

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest =hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 100_000
    )
    return f"{salt}${digest.hex()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        salt, hash_hex = stored.split("$")
    except ValueError:
        return False
    check = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 100_000
    )
    return secrets.compare_digest(check.hex(), hash_hex)

active_session: dict[str, str] = {}

def create_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    active_session[token] = username
    return token

def destroy_session(token: str ) -> None:
    active_session.pop(token, None)

def require_auth(authorization: str = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token enggak ada hiks")
    token = authorization.split(" ", 1)[1]
    username = active_session.get(token)
    if username is None:
        raise HTTPException(status_code=401, detail="TOKEN enggak valid / sudah logout")
    return username