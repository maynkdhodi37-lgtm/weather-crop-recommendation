
from backend.database.database import get_connection


# ==========================================
# GET ADMIN BY EMAIL
# ==========================================

def get_admin_by_email(email):
    """Fetch admin details using email."""

    connection = get_connection()

    try:
        admin = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash,
                created_at
            FROM admins
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        return dict(admin) if admin else None

    finally:
        connection.close()


# ==========================================
# GET ADMIN BY ID
# ==========================================

def get_admin_by_id(admin_id):
    """Fetch admin details using admin ID."""

    connection = get_connection()

    try:
        admin = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                created_at
            FROM admins
            WHERE id = ?
            """,
            (admin_id,)
        ).fetchone()

        return dict(admin) if admin else None

    finally:
        connection.close()


# ==========================================
# CREATE ADMIN
# ==========================================

def create_admin(name, email, password_hash):
    """Create a new admin record."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO admins (
                name,
                email,
                password_hash
            )
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash)
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ==========================================
# CHECK ADMIN EXISTS
# ==========================================

def admin_exists(email):
    """Check whether an admin email already exists."""

    connection = get_connection()

    try:
        admin = connection.execute(
            """
            SELECT id
            FROM admins
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        return admin is not None

    finally:
        connection.close()
