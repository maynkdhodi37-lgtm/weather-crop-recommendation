import hashlib
import hmac
import secrets

def hash_password(password):
    """
    Hash Password using PBKDF2-HMAC-SHA256.
    """
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100_000
    )

    return  f"{salt.hex()}:{password_hash.hex()}"

def verify_password(password, stored_password):
    """
    Verify a password against the stored hash.
    """

    try:
        salt_hex, stored_password_hex = stored_password.split(":")

        salt = bytes.fromhex(salt_hex)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            100_000
        )

        return hmac.compare_digest(
            password_hash.hex(),
            stored_password_hex
        )
    except (ValueError,TypeError):
        return False
