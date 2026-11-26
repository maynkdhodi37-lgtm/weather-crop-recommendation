
from backend.database.database import get_connection


def get_all_crops():
    connection = get_connection()
    try:
        crops = connection.execute(
            """
            SELECT id, crop_name, description, season,
                   soil_type, water_requirement,
                   created_at, updated_at
            FROM crops
            ORDER BY crop_name ASC
            """
        ).fetchall()

        return [dict(crop) for crop in crops]
    finally:
        connection.close()


def get_crop_by_id(crop_id):
    connection = get_connection()
    try:
        crop = connection.execute(
            """
            SELECT id, crop_name, description, season,
                   soil_type, water_requirement,
                   created_at, updated_at
            FROM crops
            WHERE id = ?
            """,
            (crop_id,)
        ).fetchone()

        return dict(crop) if crop else None
    finally:
        connection.close()


def get_crop_by_name(crop_name):
    connection = get_connection()
    try:
        crop = connection.execute(
            "SELECT id, crop_name FROM crops WHERE crop_name = ?",
            (crop_name,)
        ).fetchone()

        return dict(crop) if crop else None
    finally:
        connection.close()


def create_crop(crop_name, description, season, soil_type, water_requirement):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO crops (
                crop_name, description, season,
                soil_type, water_requirement
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (crop_name, description, season, soil_type, water_requirement)
        )

        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def update_crop(crop_id, crop_name, description, season, soil_type, water_requirement):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            UPDATE crops
            SET crop_name = ?,
                description = ?,
                season = ?,
                soil_type = ?,
                water_requirement = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                crop_name, description, season,
                soil_type, water_requirement, crop_id
            )
        )

        connection.commit()
        return cursor.rowcount > 0
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def delete_crop(crop_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM crops WHERE id = ?",
            (crop_id,)
        )

        connection.commit()
        return cursor.rowcount > 0
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
