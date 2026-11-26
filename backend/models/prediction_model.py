
from backend.database.database import get_connection


def create_prediction(
    user_id,
    nitrogen,
    phosphorus,
    potassium,
    temperature,
    humidity,
    ph,
    rainfall,
    recommended_crop,
    confidence
):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO predictions (
                user_id, nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
                recommended_crop, confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id, nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
                recommended_crop, confidence
            )
        )

        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_prediction_by_id(prediction_id):
    connection = get_connection()
    try:
        prediction = connection.execute(
            """
            SELECT *
            FROM predictions
            WHERE id = ?
            """,
            (prediction_id,)
        ).fetchone()

        return dict(prediction) if prediction else None
    finally:
        connection.close()


def get_user_predictions(user_id):
    connection = get_connection()
    try:
        predictions = connection.execute(
            """
            SELECT *
            FROM predictions
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        ).fetchall()

        return [dict(prediction) for prediction in predictions]
    finally:
        connection.close()


def get_all_predictions():
    connection = get_connection()
    try:
        predictions = connection.execute(
            """
            SELECT
                p.*,
                u.name AS user_name,
                u.email AS user_email
            FROM predictions p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.created_at DESC
            """
        ).fetchall()

        return [dict(prediction) for prediction in predictions]
    finally:
        connection.close()


def get_prediction_count():
    connection = get_connection()
    try:
        result = connection.execute(
            "SELECT COUNT(*) AS total FROM predictions"
        ).fetchone()

        return result["total"]
    finally:
        connection.close()


def get_user_prediction_history(user_id):
    connection = get_connection()

    try:
        predictions = connection.execute(
            """
            SELECT
                id,
                nitrogen,
                phosphorus,
                potassium,
                temperature,
                humidity,
                ph,
                rainfall,
                recommended_crop,
                confidence,
                created_at
            FROM predictions
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

        return [dict(prediction) for prediction in predictions]

    finally:
        connection.close()
