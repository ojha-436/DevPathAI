"""Lightweight email+password auth backed by a MongoDB `users` collection.

Passwords are stored as PBKDF2-HMAC-SHA256 hashes with a per-user salt (stdlib only,
no extra deps). Good enough for a hackathon; for production use a managed IdP / OAuth.
"""
import binascii
import hashlib
import os

from db.mongo_client import get_db

_ITERATIONS = 200_000


def _hash(password: str, salt: bytes | None = None) -> tuple[str, str]:
    if salt is None:
        salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return binascii.hexlify(salt).decode(), binascii.hexlify(dk).decode()


def signup(email: str, password: str, name: str) -> tuple[bool, str]:
    email = (email or "").strip().lower()
    if not email or not password or not name:
        return False, "Name, email, and password are all required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    db = get_db()
    if db.users.find_one({"email": email}):
        return False, "An account with this email already exists. Please log in."
    salt, pwd = _hash(password)
    db.users.insert_one({"email": email, "name": name.strip(), "salt": salt, "pwd": pwd})
    return True, "Account created. You can log in now."


def login(email: str, password: str):
    email = (email or "").strip().lower()
    db = get_db()
    u = db.users.find_one({"email": email})
    if not u:
        return False, None
    _, candidate = _hash(password, binascii.unhexlify(u["salt"]))
    if candidate == u["pwd"]:
        return True, {"email": email, "name": u.get("name", email)}
    return False, None
