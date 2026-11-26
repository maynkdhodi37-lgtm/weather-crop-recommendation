import pandas as pd
from pathlib import Path

BASH_DIR = Path(__file__).resolve().parent

DATA_PATH = BASH_DIR / "data" / "synthetic" / "crop_recommendation.csv"

REQUIRED_COLLUMNS = [
        "N", "P", "K", "temperature",
    "humidity", "ph", "rainfall", "label"
]

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset Not Found : {DATA_PATH}\n"
        "Check the Folder an Filename"
    )

df = pd.read_csv(DATA_PATH)

print("\n---- Data Validaion -----")
print("Dataset Shape :",df.shape)
print("\nColumn Name", df.columns.tolist())
print("\nMissing Value", df.isnull().sum())
print("\n dupulicate Row", df.duplicated().sum())

missing_columns = set(REQUIRED_COLLUMNS) - set(df.columns)

if missing_columns:
    print("\nError Missing colimns", sorted(missing_columns))
    raise SystemExit("Please Correct The Csv columns.")

if df["label"].isnull().any():
    raise SystemExit("Error: some crop label are missing.")

if df.empty:
    raise SystemExit("Error : Dataset is Empty.")

print("\nRows Per Columns:\n",df["label"].value_counts().sort_index())
print("\nFeture Summary:\n",df[REQUIRED_COLLUMNS[:-1]].describe())
print("\nFirst 5 rows:\n",df.head())


print("validation Checks Completed.")