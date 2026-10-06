from flask import Flask, jsonify

from backend.routes.auth_routes import auth_bp

app = Flask(__name__)

#register Blueprints

app.register_blueprint(auth_bp)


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