"""Central application configuration.

Environment values are loaded by backend.app from the project-root .env file.
Do not commit real credentials or secret keys.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BASE_DIR / "database" / "crop_recommendation.db"
ML_MODEL_PATH = BASE_DIR / "backend" / "ml_models" / "crop_recommendation_model.joblib"
