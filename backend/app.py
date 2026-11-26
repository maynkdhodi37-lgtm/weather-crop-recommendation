from flask import Flask, jsonify

import os

from dotenv import load_dotenv
from pathlib import Path

from backend.routes.auth_routes import auth_bp
from backend.routes.admin_routes import admin_bp
from backend.routes.prediction_routes import prediction_bp
from backend.routes.crop_routes import crop_bp

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env",)

app = Flask(__name__)

secret_key = os.getenv("FLASK_SECRET_KEY")

if not secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from the .env file.")

app.config["SECRET_KEY"] = secret_key
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

#register Blueprints

app.register_blueprint(auth_bp)
app.register_blueprint(prediction_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(crop_bp)


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "success": True,
        "message": "Weather Crop Recommendation API is running",
        "status": "healthy"
    })


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "success": True,
        "message": "Weather-Based Crop Recommendation System API"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )