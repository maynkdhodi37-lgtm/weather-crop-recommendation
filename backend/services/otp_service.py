
import hashlib
import hmac
import secrets

from datetime import datetime, timedelta, timezone

from backend.database.database import get_connection


OTP_LENGTH = 6
OTP_EXPIRY_MINUTES = 5
MAX_OTP_ATTEMPTS = 5


def generate_otp():
    """Generate a secure six-digit OTP."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(otp):
    """Hash OTP before storing it in the database."""
    return hashlib.sha256(
        otp.encode("utf-8")
    ).hexdigest()


def create_otp(email, purpose):
    """Create and store a new OTP."""

    otp = generate_otp()
    otp_hash = hash_otp(otp)

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=OTP_EXPIRY_MINUTES)
    ).isoformat()

    conn = get_connection()

    try:
        # Invalidate previous OTPs
        conn.execute(
            """
            UPDATE otp_verifications
            SET verified = 1
            WHERE email = ?
              AND purpose = ?
              AND verified = 0
            """,
            (email, purpose)
        )

        # Store new OTP
        conn.execute(
            """
            INSERT INTO otp_verifications (
                email,
                otp_hash,
                purpose,
                expires_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (email, otp_hash, purpose, expires_at)
        )

        conn.commit()

        return otp

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def verify_otp(email, otp, purpose, consume=True):
    """
    Verify an OTP.

    consume=False:
        Check OTP without marking it as used.

    consume=True:
        Verify and mark OTP as used.
    """

    conn = get_connection()

    try:
        otp_record = conn.execute(
            """
            SELECT
                id,
                otp_hash,
                expires_at,
                attempts,
                verified
            FROM otp_verifications
            WHERE email = ?
              AND purpose = ?
              AND verified = 0
            ORDER BY id DESC
            LIMIT 1
            """,
            (email, purpose)
        ).fetchone()

        if not otp_record:
            return False

        # Check maximum attempts
        if otp_record["attempts"] >= MAX_OTP_ATTEMPTS:
            return False

        # Check expiry
        expires_at = datetime.fromisoformat(
            otp_record["expires_at"]
        )

        if datetime.now(timezone.utc) > expires_at:
            return False

        # Hash entered OTP
        entered_otp_hash = hash_otp(otp)

        # Compare OTP hashes
        if not hmac.compare_digest(
            entered_otp_hash,
            otp_record["otp_hash"]
        ):
            conn.execute(
                """
                UPDATE otp_verifications
                SET attempts = attempts + 1
                WHERE id = ?
                """,
                (otp_record["id"],)
            )

            conn.commit()
            return False

        # Consume OTP only when requested
        if consume:
            conn.execute(
                """
                UPDATE otp_verifications
                SET verified = 1
                WHERE id = ?
                """,
                (otp_record["id"],)
            )

            conn.commit()

        return True

    finally:
        conn.close()