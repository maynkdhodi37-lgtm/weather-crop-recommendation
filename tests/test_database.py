
from backend.database.database import get_connection


def test_database_connection():
    connection = get_connection()

    try:
        result = connection.execute("SELECT 1").fetchone()

        assert result[0] == 1

    finally:
        connection.close()


def test_required_tables_exist():
    connection = get_connection()

    try:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        table_names = [table["name"] for table in tables]

        assert "users" in table_names
        assert "admins" in table_names
        assert "crops" in table_names
        assert "predictions" in table_names
        assert "otp_verifications" in table_names

    finally:
        connection.close()
