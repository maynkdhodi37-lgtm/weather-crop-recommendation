
from backend.database.database import get_connection


def get_user_dashboard_stats(user_id):
    connection = get_connection()

    try:
        total = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM predictions
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()["total"]

        popular = connection.execute(
            """
            SELECT recommended_crop, COUNT(*) AS total
            FROM predictions
            WHERE user_id = ?
            GROUP BY recommended_crop
            ORDER BY total DESC, recommended_crop ASC
            LIMIT 1
            """,
            (user_id,)
        ).fetchone()

        recent = connection.execute(
            """
            SELECT id, recommended_crop, created_at
            FROM predictions
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 5
            """,
            (user_id,)
        ).fetchall()

        crop_stats = connection.execute(
            """
            SELECT recommended_crop, COUNT(*) AS total
            FROM predictions
            WHERE user_id = ?
            GROUP BY recommended_crop
            ORDER BY total DESC
            """,
            (user_id,)
        ).fetchall()

        return {
            "total_predictions": total,
            "popular_crop": (
                popular["recommended_crop"] if popular else None
            ),
            "recent_predictions": [dict(row) for row in recent],
            "crop_statistics": [dict(row) for row in crop_stats]
        }

    finally:
        connection.close()


def get_admin_dashboard_stats():
    connection = get_connection()

    try:
        stats = connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM users) AS total_users,
                (SELECT COUNT(*) FROM admins) AS total_admins,
                (SELECT COUNT(*) FROM crops) AS total_crops,
                (SELECT COUNT(*) FROM predictions) AS total_predictions
            """
        ).fetchone()

        recent_predictions = connection.execute(
            """
            SELECT
                p.id,
                p.recommended_crop,
                p.confidence,
                p.created_at,
                u.name AS user_name,
                u.email AS user_email
            FROM predictions p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.created_at DESC
            LIMIT 5
            """
        ).fetchall()

        return {
            "total_users": stats["total_users"],
            "total_admins": stats["total_admins"],
            "total_crops": stats["total_crops"],
            "total_predictions": stats["total_predictions"],
            "recent_predictions": [
                dict(row) for row in recent_predictions
            ]
        }

    finally:
        connection.close()
