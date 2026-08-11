from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier


BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "training_readiness_model.pkl"


FEATURES = [
    "resting_heart_rate",
    "workout_heart_rate",
    "oxygen_level",
    "sleep_hours",
    "water_intake",
    "daily_steps",
    "calories_burned",
    "workout_minutes",
    "training_intensity",
    "recovery",
    "hydration",
    "fatigue_control"
]


def train_readiness_model(reports):

    training_data = []

    for report in reports:

        if "training_result" not in report:
            continue

        row = {}

        valid_report = True

        for feature in FEATURES:

            if feature not in report:
                valid_report = False
                break

            row[feature] = report[feature]

        if valid_report:

            row["training_result"] = report[
                "training_result"
            ]

            training_data.append(row)


    # We need a reasonable amount of history
    if len(training_data) < 20:
        return False


    dataframe = pd.DataFrame(
        training_data
    )

    X = dataframe[FEATURES]

    y = dataframe["training_result"]


    # Need at least two different outcomes
    if y.nunique() < 2:
        return False


    model = RandomForestClassifier(
        n_estimators=150,
        random_state=42
    )

    model.fit(
        X,
        y
    )


    joblib.dump(
        model,
        MODEL_PATH
    )

    return True


def predict_readiness(report):

    if not MODEL_PATH.exists():
        return None


    model = joblib.load(
        MODEL_PATH
    )


    input_data = {}

    for feature in FEATURES:

        if feature not in report:
            return None

        input_data[feature] = [
            report[feature]
        ]


    dataframe = pd.DataFrame(
        input_data
    )


    prediction = model.predict(
        dataframe
    )[0]


    probabilities = model.predict_proba(
        dataframe
    )[0]


    confidence = max(
        probabilities
    ) * 100


    return {
        "prediction": prediction,
        "confidence": round(
            confidence,
            1
        )
    }