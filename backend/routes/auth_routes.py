from flask import Blueprint,request,jsonify

from backend.database.database import get_connection
from backend.services.auth_service import (
    hash_password,verify_password
)
from backend.services.otp_service    import create_otp,verify_otp

auth_bp = Blueprint("auth",__name__,url_prefix="/api/auth")

#user Registration

@auth_bp.route("/register",methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success" : False,
            "message" : "Request body must contain JSON data."
        }),400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

#validation
    if not name:
        return jsonify({
            "success": False,
            "message" : "Name Is Required."
        }),400

    if not email:
        return jsonify({
            "success" : False,
            "message" : "Email Is Required."
        }),400

    if not password:
        return jsonify({
            "success" : False,
            "message" : "Password Is Required."
        }),400

    if len(password) < 8:
        return jsonify({
            "success" : False,
            "message" : "Password Must Conain At Least 8 Characters."
        }),400

    password_hash = hash_password(password)

    connection = get_connection()

    try:
        existing_user = connection.execute(
            """
            SELECT id
            FROM users
            WHERE email = ?
            """,
            (email,)
            ).fetchone()

        if existing_user:
            return jsonify({
                "success" : False,
                "message" : "User With This Email Alread Exists."
            }),409
        
    #create User
        cursor = connection.execute(
            """
            INSERT INTO users (
            name,email,password_hash
            )
            VALUES (?,?,?)
            """,
            (name,email,password_hash
            ))

        connection.commit()

        return jsonify({
            "success" : True,
            "message" : "User Registered Successfully.",
            "user" : {
                "id" : cursor.lastrowid,
                "name" : name,
                "email" : email
            }
        }),201
    
    except Exception as error:
        connection.rollback()

        return jsonify({
            "success" : False,
            "message" : "Registration Failed.",
            "error" : str(error)
        }),500
    finally:
        connection.close()

#user Login
@auth_bp.route("/login",methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success" : False,
            "message" : "Request Body Must Contain JSON data."
        }),400

    email = str(data.get("email"," ")).strip().lower()
    password = str(data.get("password"," "))

    if not email or not password:
        return jsonify({
            "success" : False,
            "message" : "Email And Password Are Required."
        }),400

    if not password:
        return jsonify({
            "success" : False,
            "message" : "Password Is Required."
        }),400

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
            (email,)).fetchone()
    
        if not user:
            return jsonify({
                "success" : False,
                "message" : "Invalid Email or Password."
            }),401

        if not verify_password(password,user['password_hash']):
            return jsonify({
                "success" : False,
                "message" : "Invalid Email or Password."
            }),401

        return jsonify({
            "success" : True,
            "message" : "Login Successful.",
            "user" : {
                "id" : user["id"],
                "name" : user["name"],
                "email" : user["email"]
            }      
            }),200
    except Exception as error:
        return jsonify({
            "success" : False,
            "message" : "Login Failed.",
            "error" : str(error)
        }),500
    finally:
        connection.close()

#admin login
@auth_bp.route("/admin-login",methods=["POST"])

def admin_login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success" : False,
            "message" : "Request Body Must Contain JSON data."
        }),400

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email:
        return jsonify({
            "success" : False,
            "message" : "Email Is Required"
        }),400

    if not password:
        return jsonify({
            "success" : False,
            "message" : "Password Is required."
        }),400

    connection = get_connection()

    try:
        admin = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash
            FROM admins
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        if not admin:
            return jsonify({
                "success" : False,
                "message" : "Invalid admin email or password."
            }),401
        
        if not verify_password(
            password,
            admin["password_hash"]
        ):
            return jsonify({
                "success" : False,
                "message" : "Invalid admin email or password"
            }),401

        return jsonify({
            "success" : True,
            "message" : "Admin Login Successful.",
            "admin" : {
                "id" : admin["id"],
                "name" : admin["name"],
                "email" : admin["email"]
            }
        }),200
    except Exception as error:
        return jsonify({
            "success" : False,
            "message" : "Admin login Failed.",
            "error" : str(error)
        }),500
    finally:
        connection.close()

#send otp

@auth_bp.route("/send-otp",methods=["POST"])
def send_otp():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success" : False,
            "message" : "Rquest body must contain JSON data."
        }),400

    email = str(data.get("email", "")).strip().lower()
    purpose = str(data.get("purpose", "")).strip().lower()

    if not email:
        return jsonify({
            "success" : False,
            "message" : "Email Is Required."
        }),400

    if purpose not in ["registration", "login"]:
        return jsonify({
            "success" : False,
            "message" : "Invalid OTP purpose."
        }),400

    try:
        otp = create_otp(email,purpose)

        #Development only

        print("=" * 40)
        print("OTP GENERATED")
        print("Email:",email)
        print("Purpose :",purpose)
        print("OTP :",otp)
        print("=" * 40)

        return jsonify({
            "success" : True,
            "message" : "OTP Generated Successfully."
        }),200
    except Exception as error:
        return jsonify({
            "sucess": False,
            "message" : "Failed to Genrate OTP",
            "error" : str(error)
        }),500

#verify otp

@auth_bp.route("/verify-otp",methods=["POST"])

def verify_otp_route():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success" : False,
            "message" : "Request Body Must Contain JSON data."
        }),400

    email = str(data.get("email", "")).strip().lower()
    otp = str(data.get("otp", "")).strip()
    purpose = str(data.get("purpose", "")).strip().lower()

    if not email:
        return jsonify ({
            "success" : False,
            "message" : "Email Is Required"
        }),400
    if not otp:
        return jsonify({
            "success" : False,
            "message" : "OTP Is Required"
        }),400
    
    if not otp.isdigit() or len(otp) !=6:
        return jsonify({
            "success" : False,
            "message" : "OTP Must Be a 6-digit Number."
        }),400

    if purpose not in ["registration","login"]:
        return jsonify({
            "success" : False,
            "message" : "Invalid OTP Purpose"
        }),400

    try:
        is_valid = verify_otp(email,otp,purpose)

        if not is_valid:
            return jsonify({
                "success" : False,
                "message" : "Invalid or Expired OTP"
            }),401
        return jsonify({
            "success" : True,
            "message" : "OTP Verified Successfully."
        }),200
    except Exception as error:
        return jsonify({
            "success" : False,
            "message" : "OTP Verifiyed Failed.",
            "error" : str(error)
        }),500

