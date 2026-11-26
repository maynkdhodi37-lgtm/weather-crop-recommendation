
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "backend"
    / "ml_models"
    / "crop_recommendation_model.joblib"
)


def test_model_file_exists():
    assert MODEL_PATH.exists()


def test_model_loads_successfully():
    saved_data = joblib.load(MODEL_PATH)

    assert "model" in saved_data
    assert "features" in saved_data


def test_model_prediction():
    saved_data = joblib.load(MODEL_PATH)

    model = saved_data["model"]
    features = saved_data["features"]

    sample = pd.DataFrame([[90, 42, 43, 20.8, 82, 6.5, 202]],columns=features)

    prediction = model.predict(sample)

    assert len(prediction) == 1
    assert isinstance(prediction[0], (str, np.str_))
