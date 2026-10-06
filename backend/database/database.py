import sqlite3
from pathlib import Path


# =========================================================
# PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_DIR = BASE_DIR / "database"

DATABASE_FILE = DATABASE_DIR / "crop_recommendation.db"

SCHEMA_FILE = Path(__file__).resolve().parent / "schema.sql"


# =========================================================
# GET DATABASE CONNECTION
# =========================================================

def get_connection():
    """
    Create and return a SQLite database connection.
    """

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)

    # Return database rows like dictionaries
    connection.row_factory = sqlite3.Row

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def init_database():
    """
    Create all database tables using schema.sql.
    """

    connection = get_connection()

    try:
        with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
            schema = file.read()

        connection.executescript(schema)

        connection.commit()

        print("Database initialized successfully.")
        print(f"Database location: {DATABASE_FILE}")

    except Exception as error:
        connection.rollback()

        print("Database initialization failed.")
        print(f"Error: {error}")

        raise

    finally:
        connection.close()


# =========================================================
# TEST DATABASE
# =========================================================

def check_tables():
    """
    Display all tables available in the database.
    """

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        )

        tables = cursor.fetchall()

        print("\nDatabase Tables:")

        for table in tables:
            print(f"- {table['name']}")

    finally:
        connection.close()


# =========================================================
# RUN DIRECTLY
# =========================================================

if __name__ == "__main__":
    init_database()
    check_tables()