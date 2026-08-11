import pandas as pd

from sklearn.linear_model import LinearRegression


def predict_performance_trend(reports):

    if len(reports) < 5:

        return {
            "trend": "Not Enough Data",
            "predicted_score": None
        }


    sorted_reports = sorted(
        reports,
        key=lambda report: report["created_at"]
    )


    performance_values = []

    for report in sorted_reports:

        if "performance" in report:
            performance_values.append(
                report["performance"]
            )


    if len(performance_values) < 5:

        return {
            "trend": "Not Enough Data",
            "predicted_score": None
        }


    # Only use recent history
    performance_values = performance_values[-10:]


    dataframe = pd.DataFrame({
        "session": range(
            len(performance_values)
        ),

        "performance":
            performance_values
    })


    X = dataframe[
        ["session"]
    ]

    y = dataframe[
        "performance"
    ]


    model = LinearRegression()

    model.fit(
        X,
        y
    )


    next_session = pd.DataFrame({
        "session": [
            len(performance_values)
        ]
    })


    predicted_score = model.predict(
        next_session
    )[0]


    slope = model.coef_[0]


    if slope > 1:

        trend = "Improving"

    elif slope < -1:

        trend = "Declining"

    else:

        trend = "Stable"


    predicted_score = max(
        0,
        min(
            100,
            predicted_score
        )
    )


    return {
        "trend": trend,

        "predicted_score": round(
            predicted_score,
            1
        ),

        "change_rate": round(
            slope,
            2
        )
    }