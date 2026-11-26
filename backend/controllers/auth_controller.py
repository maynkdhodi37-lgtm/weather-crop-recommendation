
from flask import Blueprint, request, jsonify, session

from backend.models.user_model import (
    get_user_by_email,
    get_user_by_id,
    create_user,
    user_exists
)

from backend.models.admin_model import get_admin_by_email

from backend.services.mail_service import send_otp_email
from backend.services.auth_service import hash_password, verify_password
from backend.services.otp_service import create_otp, verify_otp


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# ==========================================
# DIRECT REGISTRATION (DISABLED)
# ==========================================

@auth_bp.route("/register", methods=["POST"])
def register():

    return jsonify({
        "success": False,
        "message": "Direct registration is disabled. Please register using email OTP."
    })


# ==========================================
# USER LOGIN
# ==========================================


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must contain JSON data."
        }), 400

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    try:
        # 1. Check user credentials
        user = get_user_by_email(email)

        if user and verify_password(password, user["password_hash"]):

            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]

            return jsonify({
                "success": True,
                "role": "user",
                "message": "User Login Successful.",
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"]
                }
            }), 200

        # 2. If user login fails, check admin credentials
        admin = get_admin_by_email(email)

        if admin and verify_password(password, admin["password_hash"]):

            session.clear()
            session["admin_id"] = admin["id"]
            session["admin_name"] = admin["name"]
            session["admin_email"] = admin["email"]

            return jsonify({
                "success": True,
                "role": "admin",
                "message": "Admin Login Successful.",
                "admin": {
                    "id": admin["id"],
                    "name": admin["name"],
                    "email": admin["email"]
                }
            }), 200

        return jsonify({
            "success": False,
            "message": "Invalid Email or Password."
        }), 401

    except Exception as error:
        print("Login Error:", str(error))

        return jsonify({
            "success": False,
            "message": "Login Failed."
        }), 500


# ==========================================
# ADMIN LOGIN
# ==========================================

@auth_bp.route("/admin-login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must contain JSON data."
        }), 400

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email:
        return jsonify({
            "success": False,
            "message": "Email is required."
        }), 400

    if not password:
        return jsonify({
            "success": False,
            "message": "Password is required."
        }), 400

    try:
        # Fetch admin through Admin Model
        admin = get_admin_by_email(email)

        if not admin:
            return jsonify({
                "success": False,
                "message": "Invalid admin email or password."
            }), 401

        if not verify_password(password, admin["password_hash"]):
            return jsonify({
                "success": False,
                "message": "Invalid admin email or password."
            }), 401

        # Create separate admin session
        session.clear()
        session["admin_id"] = admin["id"]
        session["admin_name"] = admin["name"]
        session["admin_email"] = admin["email"]

        return jsonify({
            "success": True,
            "message": "Admin Login Successful.",
            "admin": {
                "id": admin["id"],
                "name": admin["name"],
                "email": admin["email"]
            }
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": "Admin login Failed.",
            "error": str(error)
        }), 500


# ==========================================
# SEND OTP
# ==========================================

@auth_bp.route("/send-otp", methods=["POST"])
def send_otp():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must contain JSON data."
        }), 400

    email = str(data.get("email", "")).strip().lower()
    purpose = str(data.get("purpose", "registration")).strip().lower()

    if not email:
        return jsonify({
            "success": False,
            "message": "Email is required."
        }), 400

    # Only registration OTP is supported
    if purpose != "registration":
        return jsonify({
            "success": False,
            "message": "Invalid OTP purpose."
        }), 400

    try:
        otp = create_otp(email, purpose)

        send_otp_email(email, otp, purpose)

        return jsonify({
            "success": True,
            "message": "OTP Sent Successfully To Your Email."
        }), 200

    except Exception as error:
        print("OTP Sending Failed:", str(error))

        return jsonify({
            "success": False,
            "message": "Unable To Send OTP. Please Try Again."
        }), 500


# ==========================================
# VERIFY OTP
# ==========================================

@auth_bp.route("/verify-otp", methods=["POST"])
def verify_otp_route():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must contain JSON data."
        }), 400

    email = str(data.get("email", "")).strip().lower()
    otp = str(data.get("otp", "")).strip()
    purpose = str(data.get("purpose", "")).strip().lower()

    if not email:
        return jsonify({
            "success": False,
            "message": "Email is required."
        }), 400

    if not otp:
        return jsonify({
            "success": False,
            "message": "OTP is required."
        }), 400

    if not otp.isdigit() or len(otp) != 6:
        return jsonify({
            "success": False,
            "message": "OTP must be a 6-digit number."
        }), 400

    if purpose not in ["registration", "login"]:
        return jsonify({
            "success": False,
            "message": "Invalid OTP purpose."
        }), 400

    try:
        # Do not consume OTP here.
        # Registration consumes it in register_with_otp().
        is_valid = verify_otp(email, otp, purpose, consume=False)

        if not is_valid:
            return jsonify({
                "success": False,
                "message": "Invalid or Expired OTP."
            }), 401

        return jsonify({
            "success": True,
            "message": "OTP Verified Successfully."
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": "OTP Verification Failed.",
            "error": str(error)
        }), 500


# ==========================================
# OTP REGISTRATION
# ==========================================

@auth_bp.route("/register-with-otp", methods=["POST"])
def register_with_otp():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must contain JSON data."
        }), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    otp = str(data.get("otp", "")).strip()

    # Validation
    if not name:
        return jsonify({
            "success": False,
            "message": "Name is required."
        }), 400

    if not email:
        return jsonify({
            "success": False,
            "message": "Email is required."
        }), 400

    if not password:
        return jsonify({
            "success": False,
            "message": "Password is required."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 8 characters."
        }), 400

    if not otp:
        return jsonify({
            "success": False,
            "message": "OTP is required."
        }), 400

    if not otp.isdigit() or len(otp) != 6:
        return jsonify({
            "success": False,
            "message": "OTP must be a 6-digit number."
        }), 400

    try:
        # Check existing user through User Model
        if user_exists(email):
            return jsonify({
                "success": False,
                "message": "User with this email already exists."
            }), 409

        # Verify and consume registration OTP
        if not verify_otp(email, otp, "registration"):
            return jsonify({
                "success": False,
                "message": "Invalid or expired OTP."
            }), 401

        # Hash password
        password_hash = hash_password(password)

        # Create user through User Model
        user_id = create_user(name, email, password_hash)

        return jsonify({
            "success": True,
            "message": "User Registered Successfully Using OTP.",
            "user": {
                "id": user_id,
                "name": name,
                "email": email
            }
        }), 201

    except Exception as error:
        return jsonify({
            "success": False,
            "message": "OTP Registration Failed.",
            "error": str(error)
        }), 500


# ==========================================
# OTP LOGIN (LEGACY ROUTE)
# ==========================================

@auth_bp.route("/login-with-otp", methods=["POST"])
def login_with_otp():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must contain JSON data."
        }), 400

    email = str(data.get("email", "")).strip().lower()
    otp = str(data.get("otp", "")).strip()

    if not email:
        return jsonify({
            "success": False,
            "message": "Email is required."
        }), 400

    if not otp.isdigit() or len(otp) != 6:
        return jsonify({
            "success": False,
            "message": "OTP must be a 6-digit number."
        }), 400

    try:
        # Fetch user through User Model
        user = get_user_by_email(email)

        if not user:
            return jsonify({
                "success": False,
                "message": "User Account Not Found."
            }), 400

        if not verify_otp(email, otp, "login"):
            return jsonify({
                "success": False,
                "message": "Invalid OTP Or Expired OTP."
            }), 401

        return jsonify({
            "success": True,
            "message": "OTP Login Successful.",
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": "OTP Login Failed.",
            "error": str(error)
        }), 500


# ==========================================
# USER LOGOUT
# ==========================================

@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logged out successfully."
    }), 200


# ==========================================
# USER PROFILE
# ==========================================

@auth_bp.route("/profile", methods=["GET"])
def get_profile():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "success": False,
            "message": "Please log in to view your profile."
        }), 401

    try:
        # Fetch profile through User Model
        user = get_user_by_id(user_id)

        if user is None:
            session.clear()

            return jsonify({
                "success": False,
                "message": "User account not found."
            }), 404

        return jsonify({
            "success": True,
            "user": user
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": "Unable to load user profile.",
            "error": str(error)
        }), 500
