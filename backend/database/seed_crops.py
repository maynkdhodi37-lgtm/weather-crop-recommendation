
import pandas as pd

from backend.database.database import get_connection

DATASET_PATH = "ml/data/synthetic/crop_recommendation.csv"


def seed_crops():
    dataset = pd.read_csv(DATASET_PATH)

    crop_names = sorted(
        dataset["label"].dropna().str.strip().unique().tolist()
    )

    connection = get_connection()

    try:
        inserted = 0

        for crop_name in crop_names:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO crops (crop_name)
                VALUES (?)
                """,
                (crop_name,)
            )

            inserted += cursor.rowcount

        connection.commit()

        total = connection.execute(
            "SELECT COUNT(*) FROM crops"
        ).fetchone()[0]

        print("Crop seeding completed.")
        print("Dataset crop names:", len(crop_names))
        print("New crops inserted:", inserted)
        print("Total crops in database:", total)

    except Exception as error:
        connection.rollback()
        print("Crop seeding failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    seed_crops()
