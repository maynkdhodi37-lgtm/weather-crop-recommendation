
from backend.database.database import get_connection


# ==========================================
# GET USER BY EMAIL
# ==========================================

def get_user_by_email(email):
    """Fetch a user using their email address."""

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        return dict(user) if user else None

    finally:
        connection.close()


# ==========================================
# GET USER BY ID
# ==========================================

def get_user_by_id(user_id):
    """Fetch user profile using user ID."""

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return dict(user) if user else None

    finally:
        connection.close()


# ==========================================
# CREATE NEW USER
# ==========================================

def create_user(name, email, password_hash):
    """Insert a new user into the database."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (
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
# CHECK EXISTING USER
# ==========================================

def user_exists(email):
    """Check whether an email is already registered."""

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        return user is not None

    finally:
        connection.close()

# ==========================================
# GET ALL REGISTERED USERS (ADMIN)
# ==========================================

def get_all_users():
    """Fetch all registered users without exposing passwords."""

    connection = get_connection()

    try:
        users = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                created_at
            FROM users
            ORDER BY created_at DESC
            """
        ).fetchall()

        return [dict(user) for user in users]

    finally:
        connection.close()
