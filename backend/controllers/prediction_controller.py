from flask import Blueprint,request,jsonify,session
from pathlib import Path
import joblib
import pandas as pd

from backend.services.prediction_service import save_prediction,get_prediction_history
from backend.services.dashboard_service import get_user_dashboard

prediction_bp = Blueprint(
    "prediction",
    __name__,
    url_prefix = "/api"
)

BASH_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASH_DIR
    / "backend"
    / "ml_models"
    / "crop_recommendation_model.joblib"
)

saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]

features = saved_data["features"]

@prediction_bp.route("predict",methods=["POST"])

def predict_crop():

    # check a whether the use is logged in
    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "success" : False,
            "message" : "Please log in before making prediction."
        }),401

    data = request.get_json(silent=True)

    if not isinstance(data,dict):
        return jsonify({
            "success" : False,
            "message" : "Please send Valid JSON data."
        }),400

    missing_features = [
        feature for feature in features
        if feature not in data
    ]

    if missing_features:
        return jsonify({
            "success" : False,
            "message" : "Missing Required Features.",
            "missing_features" : missing_features
        }),400

    try:
        values = [float(data[feature]) for feature in features]
    except(ValueError,TypeError):
        return jsonify({
            "success" : False,
            "message" : "All Feature Must be Numeric."
        }),400

    if not all(pd.notna(value) for value in values):
        return jsonify({
            "success" : False,
            "message" : "Features cannot contain NaN Values."
        }),400

    input_data = pd.DataFrame([values],columns=features)

    prediction = model.predict(input_data)[0]

    try:
        prediction_id = save_prediction(
            user_id=int(user_id),
            nitrogen=values[features.index("N")],
            phosphorus=values[features.index("P")],
            potassium=values[features.index("K")],
            temperature=values[features.index("temperature")],
            humidity=values[features.index("humidity")],
            ph=values[features.index("ph")],
            rainfall=values[features.index("rainfall")],
            recommended_crop=prediction,
            confidence=None
        )
    except Exception:
        return jsonify({
            "success" : False,
            "message" : "Prediction was generated, but saving it failed."
        }),500
    return jsonify({
        "success" : True,
        "message" : saved_data["model_name"],
        "predicted_crop" : str(prediction),
    }),200


@prediction_bp.route("/history", methods=["GET"])
def prediction_history():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "success": False,
            "message": "Please log in to view prediction history"
        }), 401

    try:
        history = get_prediction_history(int(user_id))

        return jsonify({
            "success": True,
            "count": len(history),
            "history": history
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to load prediction history."
        }), 500

@prediction_bp.route("/dashboard", methods=["GET"])
def user_dashboard():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "success": False,
            "message": "Please log in to view your dashboard."
        }), 401

    try:
        dashboard_data = get_user_dashboard(int(user_id))

        return jsonify({
            "success": True,
            **dashboard_data
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to load dashboard data."
        }), 500
