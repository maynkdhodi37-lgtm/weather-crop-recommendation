
from backend.models.prediction_model import (
    create_prediction,
    get_user_prediction_history,
    get_all_predictions
)


# ==========================================
# SAVE USER PREDICTION
# ==========================================

def save_prediction(
    user_id,
    nitrogen,
    phosphorus,
    potassium,
    temperature,
    humidity,
    ph,
    rainfall,
    recommended_crop,
    confidence=None
):
    return create_prediction(
        user_id=user_id,
        nitrogen=nitrogen,
        phosphorus=phosphorus,
        potassium=potassium,
        temperature=temperature,
        humidity=humidity,
        ph=ph,
        rainfall=rainfall,
        recommended_crop=recommended_crop,
        confidence=confidence
    )


# ==========================================
# GET USER PREDICTION HISTORY
# ==========================================

def get_prediction_history(user_id):
    return get_user_prediction_history(user_id)


# ==========================================
# GET ALL PREDICTIONS (ADMIN)
# ==========================================

def get_all_admin_predictions():
    return get_all_predictions()
