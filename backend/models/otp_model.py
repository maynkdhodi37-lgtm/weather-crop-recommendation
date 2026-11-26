
from backend.database.database import get_connection


def invalidate_active_otps(email, purpose):
    connection = get_connection()
    try:
        connection.execute(
            """
            UPDATE otp_verifications
            SET verified = 1
            WHERE email = ? AND purpose = ? AND verified = 0
            """,
            (email, purpose)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_otp_record(email, otp_hash, purpose, expires_at):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO otp_verifications
            (email, otp_hash, purpose, expires_at)
            VALUES (?, ?, ?, ?)
            """,
            (email, otp_hash, purpose, expires_at)
        )
        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_latest_active_otp(email, purpose):
    connection = get_connection()
    try:
        record = connection.execute(
            """
            SELECT id, otp_hash, expires_at, attempts, verified
            FROM otp_verifications
            WHERE email = ? AND purpose = ? AND verified = 0
            ORDER BY id DESC
            LIMIT 1
            """,
            (email, purpose)
        ).fetchone()

        return dict(record) if record else None
    finally:
        connection.close()


def increment_otp_attempts(otp_id):
    connection = get_connection()
    try:
        connection.execute(
            """
            UPDATE otp_verifications
            SET attempts = attempts + 1
            WHERE id = ?
            """,
            (otp_id,)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def mark_otp_verified(otp_id):
    connection = get_connection()
    try:
        connection.execute(
            """
            UPDATE otp_verifications
            SET verified = 1
            WHERE id = ?
            """,
            (otp_id,)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
