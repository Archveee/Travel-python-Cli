import hashlib
import secrets


def hash_password(password, salt=None):
    """Menghasilkan salt dan hash password menggunakan PBKDF2-HMAC-SHA256."""
    if salt is None:
        salt = secrets.token_hex(16)

    pwd_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    return salt, pwd_hash


def verify_password(password, salt, expected_hash):
    """Memverifikasi kecocokan password input dengan hash tersimpan."""
    _, calculated_hash = hash_password(password, salt)
    return secrets.compare_digest(calculated_hash, expected_hash)
