
from flask import Blueprint, jsonify, session

from backend.services.dashboard_service import get_admin_dashboard
from backend.services.admin_service import get_all_registered_users
from backend.services.prediction_service import get_all_admin_predictions
admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/api/admin"
)


# ==========================================
# VERIFY ADMIN SESSION
# ==========================================

@admin_bp.route("/verify", methods=["GET"])
def verify_admin():

    if "admin_id" not in session:
        return jsonify({
            "success": False,
            "message": "Admin authentication required."
        }), 401

    return jsonify({
        "success": True,
        "message": "Admin session is valid.",
        "admin": {
            "id": session["admin_id"],
            "name": session["admin_name"],
            "email": session["admin_email"]
        }
    }), 200


# ==========================================
# ADMIN LOGOUT
# ==========================================

@admin_bp.route("/logout", methods=["POST"])
def admin_logout():

    if "admin_id" not in session:
        return jsonify({
            "success": False,
            "message": "No active admin session."
        }), 401

    session.clear()

    return jsonify({
        "success": True,
        "message": "Admin Logged out Successfully."
    }), 200


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@admin_bp.route("/dashboard", methods=["GET"])
def admin_dashboard():

    if "admin_id" not in session:
        return jsonify({
            "success": False,
            "message": "Admin authentication required."
        }), 401

    try:
        dashboard_data = get_admin_dashboard()

        return jsonify({
            "success": True,
            "message": "Admin dashboard data loaded successfully.",
            "dashboard": dashboard_data
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to load admin dashboard."
        }), 500

# ==========================================
# GET ALL REGISTERED USERS
# ==========================================

@admin_bp.route("/users", methods=["GET"])
def admin_users():

    if "admin_id" not in session:
        return jsonify({
            "success": False,
            "message": "Admin authentication required."
        }), 401

    try:
        users = get_all_registered_users()

        return jsonify({
            "success": True,
            "message": "Users loaded successfully.",
            "total_users": len(users),
            "users": users
        }), 200

    except Exception as error:
        print("Admin Users Error:", str(error))

        return jsonify({
            "success": False,
            "message": "Unable to load registered users."
        }), 500

# ==========================================
# GET ALL PREDICTIONS (ADMIN)
# ==========================================

@admin_bp.route("/predictions", methods=["GET"])
def admin_predictions():

    if "admin_id" not in session:
        return jsonify({
            "success": False,
            "message": "Admin authentication required."
        }), 401

    try:
        predictions = get_all_admin_predictions()

        return jsonify({
            "success": True,
            "message": "Predictions loaded successfully.",
            "total_predictions": len(predictions),
            "predictions": predictions
        }), 200

    except Exception as error:
        print("Admin Predictions Error:", str(error))

        return jsonify({
            "success": False,
            "message": "Unable to load predictions."
        }), 500
