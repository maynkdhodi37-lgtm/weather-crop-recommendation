from pathlib import Path
import joblib
import pandas as pd


from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.metrics import confusion_matrix

BASH_DIR = Path(__file__).resolve().parent

DATA_PATH = BASH_DIR  / "data" / "synthetic" / "crop_recommendation.csv"

MODEL_DIR = BASH_DIR.parent / "backend" / "ml_models"

MODEL_DIR.mkdir(parents=True,exist_ok=True)

df = pd.read_csv(DATA_PATH)

features = [
    "N" , "P" , "K" , "temperature",
    "humidity" , "ph" , "rainfall"
]

X = df[features]

y = df["label"]

#split data : 80% training and 20% testing

X_train, X_test, y_train , y_test = train_test_split(X,y,
    test_size=0.20,random_state=42,stratify=y)

#train two model

models = {
    "Decision Tree" : DecisionTreeClassifier(
        random_state=42
    ),

    "Random Forest" : RandomForestClassifier(
        n_estimators=200,
        random_state=42
    )
}

best_model = None
best_accuracy = -1
best_name = None

for name, model in models.items():
    print(f"\n{"=" * 45}")
    print(f"Training :{name}")

    model.fit(X_train,y_train)
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test,predictions)

    print(f"Test Accuracy : {accuracy:.4f}")
    print(f"\nClassification report :")
    print(classification_report(y_test,predictions,zero_division=0))

    print("Confusion Matrix Shape:",
          confusion_matrix(y_test,predictions).shape)

    if accuracy > best_accuracy:
        best_accuracy = accuracy
        best_model = model
        best_name = name

#save selected model and its feature order

model_path = MODEL_DIR / "crop_recommendation_model.joblib"

joblib.dump(
    {
        "model" : best_model,
        "features" : features,
        "model_name" : best_name
    },
    model_path
)

print("\n"  + "=" * 45)
print("MODEL TRAINING COMPLETED")
print("Selected Model :-", best_name)
print(f"Test Accuracy :- {best_accuracy:.4f}")
print("Saved Path :-",model_path)
