from pathlib import Path
import pandas as pd
import joblib

BASH_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASH_DIR.parent
    / "backend"
    / "models"
    / "crop_recommendation_model.joblib"
)

print("Loading model from :-",MODEL_PATH)

saved_data = joblib.load(MODEL_PATH)

model = saved_data['model']
features = saved_data['features']

#example test input; values are for software testing only

sample = pd.DataFrame(
    [[90,42,43,20.88,82.00,6.50,202.94]],
    columns=features
)

prediction = model.predict(sample)[0]

print("\nModel Name :-",saved_data["model_name"])
print("Input Features :-",features)
print("predicted Crop :-",prediction)
print("prediction Test :- Passed")