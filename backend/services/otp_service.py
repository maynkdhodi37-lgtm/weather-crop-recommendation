import hashlib
import hmac
import secrets
from datetime import datetime,timedelta,timezone

from backend.database.database import get_connection

OTP_LENGTH = 6
OPT_EXPIRY_MINUTES = 5
MAX_OPT_ATTEMPTS = 5

def generate_otp():
    """ 
    Generate a secure 6-digit OTP.
    """

    return f"{secrets.randbelow(1_000_000):06d}"

def hash_otp(otp):
    """
    Hash OTP before storing it in the database.
    """

    return hashlib.sha256(
        otp.encode("utf-8")
    ).hexdigest()

def create_otp(email,purpose):
    """
    Create and store a new OTP.

    purpose:
       registration
       login
    Returns the plain OTP for Development/testing.
    """

    otp = generate_otp()
    otp_hash = hash_otp(otp)

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=OPT_EXPIRY_MINUTES)
    ).isoformat()

    conn = get_connection()

    try:

        #Invalidate previous Opts for this email and prpose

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

        #store new opt
        conn.execute(
            """
            INSERT INTO  otp_verifications
            (
            email,
            otp_hash,
            purpose,
            expires_at
            )
            VALUES (?,?,?,?)
            """,
            (
                email,otp_hash,purpose,expires_at
            )
        )

        conn.commit()

        return otp

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.commit()

def verify_otp(email,otp,purpose):
    """
    Verify an OTP.
    
    Returns:
      True -> OTP valid
      False -> OTP Invalid.expired/too many attempts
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

        #check maximum attempts
        if otp_record["attempts"] >= MAX_OPT_ATTEMPTS:
            return False
        
        #check expiry
        exires_at = datetime.fromisoformat(
            otp_record["expires_at"]
        )

        if datetime.now(timezone.utc) > exires_at:
            return False

        #Hash Entered Otp
        entered_otp_hash = hash_otp(otp)

        #compare hashes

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

        #otp is valid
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
        conn.commit()
        