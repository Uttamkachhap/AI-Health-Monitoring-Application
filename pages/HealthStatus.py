from navigation import show_navigation
from datetime import datetime
import base64
import math
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pymongo
import streamlit as st


# =================================================
# PAGE CONFIGURATION
# =================================================

st.set_page_config(
    page_title="Athlete Health Analysis",
    page_icon="🏃",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =================================================
# PROJECT PATHS
# =================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSS_PATH = BASE_DIR / "CSS" / "health_status.css"
IMAGE_PATH = BASE_DIR / "Images" / "health_analysis.png"


# =================================================
# LOAD CSS AND BACKGROUND IMAGE
# =================================================

def load_page_style(css_path: Path, image_path: Path) -> None:
    try:
        encoded_image = base64.b64encode(
            image_path.read_bytes()
        ).decode()

        css = css_path.read_text(encoding="utf-8")

        css = css.replace(
            "HEALTH_BACKGROUND",
            f"data:image/png;base64,{encoded_image}"
        )

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    except FileNotFoundError as error:
        st.error(f"Required file not found: {error}")
        st.stop()


load_page_style(
    CSS_PATH,
    IMAGE_PATH
)


# =================================================
# LOGIN PROTECTION
# =================================================

if not st.session_state.get("user"):
    st.error("Please sign in first.")

    if st.button("Go to Sign In"):
        st.switch_page("index.py")

    st.stop()

show_navigation()


username = st.session_state["user"]
password = st.session_state["password"]


# =================================================
# MONGODB CONNECTION
# =================================================

try:
    connection = pymongo.MongoClient(
        st.secrets["MONGO_URI"]
    )

    database = connection["iter"]

    user_table = database["user_info"]
    health_reports = database["health_reports"]

    user_data = user_table.find_one({
        "user_name": username,
        "password": password
    })

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


if not user_data:
    st.error("User profile could not be found.")
    st.stop()


# =================================================
# ATHLETE REPORT INFORMATION
# =================================================

try:
    total_analyses = health_reports.count_documents({
        "user_name": username
    })

    last_report = health_reports.find_one(
        {"user_name": username},
        sort=[("created_at", -1)]
    )

except Exception:
    total_analyses = 0
    last_report = None


if last_report and last_report.get("created_at"):
    last_analysis = last_report["created_at"]

    if isinstance(last_analysis, datetime):
        last_analysis_text = last_analysis.strftime(
            "%d %b %Y"
        )
    else:
        last_analysis_text = str(last_analysis)

else:
    last_analysis_text = "No analysis yet"


# =================================================
# ATHLETE LEVEL
# =================================================

if total_analyses < 10:
    athlete_level = "Beginner"

elif total_analyses < 50:
    athlete_level = "Intermediate"

else:
    athlete_level = "Advanced"


# =================================================
# SESSION STATE FOR ANALYSIS
# =================================================

if "athlete_analysis" not in st.session_state:
    st.session_state["athlete_analysis"] = {
        "completed": False,
        "recovery": 10,
        "hydration": 10,
        "performance": 10,
        "sleep_quality": 10,
        "readiness": 10,
        "fatigue_control": 10
    }


# =================================================
# HELPER FUNCTIONS
# =================================================

def limit_score(value: float) -> float:
    """Keep a score between 0 and 100."""

    return max(0, min(100, round(value, 1)))


def calculate_sleep_score(sleep_hours: float) -> float:
    if 7.0 <= sleep_hours <= 9.0:
        return 100

    if 6.0 <= sleep_hours < 7.0:
        return 75

    if 9.0 < sleep_hours <= 10.0:
        return 80

    if 5.0 <= sleep_hours < 6.0:
        return 50

    return 30


def calculate_hydration_score(
    water_intake: float
) -> float:

    if water_intake >= 3.5:
        return 100

    if water_intake >= 3.0:
        return 90

    if water_intake >= 2.5:
        return 75

    if water_intake >= 2.0:
        return 60

    if water_intake >= 1.5:
        return 40

    return 20


def calculate_vital_score(
    resting_heart_rate: int,
    oxygen_level: int,
    systolic_bp: int,
    diastolic_bp: int
) -> float:

    score = 0

    # Resting heart rate
    if 50 <= resting_heart_rate <= 80:
        score += 25
    elif 45 <= resting_heart_rate <= 90:
        score += 18
    else:
        score += 8

    # Oxygen saturation
    if oxygen_level >= 97:
        score += 25
    elif oxygen_level >= 95:
        score += 20
    elif oxygen_level >= 92:
        score += 12
    else:
        score += 5

    # Systolic blood pressure
    if 100 <= systolic_bp <= 129:
        score += 25
    elif 90 <= systolic_bp <= 139:
        score += 18
    else:
        score += 8

    # Diastolic blood pressure
    if 60 <= diastolic_bp <= 84:
        score += 25
    elif 55 <= diastolic_bp <= 89:
        score += 18
    else:
        score += 8

    return limit_score(score)


def calculate_performance_score(
    daily_steps: int,
    workout_minutes: int,
    calories_burned: int,
    training_intensity: int
) -> float:

    steps_score = min(
        daily_steps / 10000 * 100,
        100
    )

    workout_score = min(
        workout_minutes / 75 * 100,
        100
    )

    calories_score = min(
        calories_burned / 700 * 100,
        100
    )

    intensity_score = min(
        training_intensity / 8 * 100,
        100
    )

    performance = (
        steps_score * 0.25
        + workout_score * 0.35
        + calories_score * 0.20
        + intensity_score * 0.20
    )

    return limit_score(performance)


def create_radar_chart(
    recovery: float,
    hydration: float,
    performance: float,
    sleep_quality: float,
    readiness: float,
    fatigue_control: float
):
    labels = [
        "Recovery",
        "Hydration",
        "Performance",
        "Sleep Quality",
        "Readiness",
        "Fatigue Control"
    ]

    values = [
        recovery,
        hydration,
        performance,
        sleep_quality,
        readiness,
        fatigue_control
    ]

    number_of_categories = len(labels)

    angles = [
        index / number_of_categories * 2 * math.pi
        for index in range(number_of_categories)
    ]

    # Close the spider shape
    values += values[:1]
    angles += angles[:1]

    figure, axis = plt.subplots(
        figsize=(5.6, 5.6),
        subplot_kw={"polar": True}
    )

    figure.patch.set_alpha(0)
    axis.set_facecolor("none")

    # Start first category from the top
    axis.set_theta_offset(math.pi / 2)
    axis.set_theta_direction(-1)

    axis.set_xticks(angles[:-1])

    axis.set_xticklabels(
        labels,
        fontsize=10,
        fontweight="bold"
    )

    axis.tick_params(
        axis="x",
        pad=13,
        colors="white"
    )

    axis.set_ylim(0, 100)

    axis.set_yticks([
        20,
        40,
        60,
        80,
        100
    ])

    axis.set_yticklabels(
        ["20", "40", "60", "80", "100"],
        fontsize=8
    )

    axis.tick_params(
        axis="y",
        colors="#cbd5e1"
    )

    axis.grid(
        alpha=0.35,
        linewidth=0.8
    )

    axis.spines["polar"].set_alpha(0.4)

    axis.plot(
        angles,
        values,
        linewidth=2.5,
        marker="o"
    )

    axis.fill(
        angles,
        values,
        alpha=0.25
    )

    figure.tight_layout()

    return figure


# =================================================
# PAGE HEADING
# =================================================

st.markdown(
    """<div class="health-title">
Athlete Health Analysis
</div>

<div class="health-subtitle">
Know your body, monitor recovery and improve your performance.
</div>""",
    unsafe_allow_html=True
)


# =================================================
# MAIN PAGE LAYOUT
# =================================================

left_column, right_column = st.columns(
    [0.9, 1.35],
    gap="large"
)


# =================================================
# LEFT SIDE
# =================================================

with left_column:

    # ---------------------------------------------
    # ATHLETE OVERVIEW
    # ---------------------------------------------

    with st.container(
        border=True,
        key="athlete_overview"
    ):

        st.markdown(
            f"""<div class="overview-heading">
👤 Athlete Overview
</div>

<div class="athlete-name">
{user_data.get("user_name", "Athlete")}
</div>

<div class="overview-row">
<span>📅 Last Analysis</span>
<strong>{last_analysis_text}</strong>
</div>

<div class="overview-row">
<span>🩸 Blood Group</span>
<strong>{user_data.get("blood_group", "Not provided")}</strong>
</div>

<div class="overview-row">
<span>🎂 Age</span>
<strong>{user_data.get("age", "Not provided")}</strong>
</div>

<div class="overview-row">
<span>🏃 Athlete Level</span>
<strong>{athlete_level}</strong>
</div>

<div class="overview-row">
<span>📊 Total Analyses</span>
<strong>{total_analyses}</strong>
</div>""",
            unsafe_allow_html=True
        )


    # ---------------------------------------------
    # RADAR CHART
    # ---------------------------------------------

    with st.container(
        border=True,
        key="performance_chart"
    ):

        result = st.session_state["athlete_analysis"]

        chart_status = (
            "Analysis completed"
            if result["completed"]
            else "Ready to analyse"
        )

        st.markdown(
            f"""<div class="chart-header">
<div class="chart-heading">
Today's Performance
</div>

<div class="chart-status">
{chart_status}
</div>
</div>""",
            unsafe_allow_html=True
        )

        radar_figure = create_radar_chart(
            result["recovery"],
            result["hydration"],
            result["performance"],
            result["sleep_quality"],
            result["readiness"],
            result["fatigue_control"]
        )

        st.pyplot(
            radar_figure,
            use_container_width=True,
            clear_figure=True
        )

        plt.close(radar_figure)

        if result["completed"]:

            status_1, status_2 = st.columns(2)

            with status_1:
                st.metric(
                    "Recovery",
                    f"{result['recovery']:.0f}%"
                )

                st.metric(
                    "Performance",
                    f"{result['performance']:.0f}%"
                )

            with status_2:
                st.metric(
                    "Readiness",
                    f"{result['readiness']:.0f}%"
                )

                fatigue_level = (
                    "Low"
                    if result["fatigue_control"] >= 75
                    else "Moderate"
                    if result["fatigue_control"] >= 50
                    else "High"
                )

                st.metric(
                    "Fatigue",
                    fatigue_level
                )

        else:
            st.info(
                "Complete the form and click "
                "'Analyse Performance' to generate the chart."
            )


# =================================================
# RIGHT SIDE: HEALTH ANALYSIS FORM
# =================================================

with right_column:

    with st.container(
        border=True,
        key="analysis_form"
    ):

        st.markdown(
            """<div class="form-heading">
Enter Today's Data
</div>

<div class="form-text">
Fill in your health, recovery and training details.
</div>""",
            unsafe_allow_html=True
        )


        # -----------------------------------------
        # VITAL SIGNS
        # -----------------------------------------

        st.markdown(
            """<div class="form-section-title vital-title">
❤️ 1. Vital Signs
</div>""",
            unsafe_allow_html=True
        )

        vital_1, vital_2 = st.columns(2)

        with vital_1:
            resting_heart_rate = st.number_input(
                "Resting Heart Rate (BPM)",
                min_value=30,
                max_value=200,
                value=70,
                step=1
            )

            systolic_bp = st.number_input(
                "Systolic Blood Pressure",
                min_value=70,
                max_value=250,
                value=120,
                step=1
            )

        with vital_2:
            workout_heart_rate = st.number_input(
                "Workout Heart Rate (BPM)",
                min_value=50,
                max_value=240,
                value=130,
                step=1
            )

            diastolic_bp = st.number_input(
                "Diastolic Blood Pressure",
                min_value=40,
                max_value=150,
                value=80,
                step=1
            )

        oxygen_level = st.number_input(
            "Oxygen Saturation SpO₂ (%)",
            min_value=50,
            max_value=100,
            value=98,
            step=1
        )


        # -----------------------------------------
        # RECOVERY AND HYDRATION
        # -----------------------------------------

        st.markdown(
            """<div class="form-section-title recovery-title">
🌙 2. Recovery & Hydration
</div>""",
            unsafe_allow_html=True
        )

        recovery_1, recovery_2 = st.columns(2)

        with recovery_1:
            sleep_hours = st.slider(
                "Sleep Hours",
                min_value=0.0,
                max_value=12.0,
                value=8.0,
                step=0.5
            )

        with recovery_2:
            water_intake = st.slider(
                "Water Intake (Litres)",
                min_value=0.0,
                max_value=8.0,
                value=3.0,
                step=0.5
            )


        # -----------------------------------------
        # TRAINING ACTIVITY
        # -----------------------------------------

        st.markdown(
            """<div class="form-section-title training-title">
🏃 3. Training Activity
</div>""",
            unsafe_allow_html=True
        )

        activity_1, activity_2 = st.columns(2)

        with activity_1:
            daily_steps = st.number_input(
                "Daily Steps",
                min_value=0,
                max_value=100000,
                value=8000,
                step=100
            )

            workout_minutes = st.number_input(
                "Workout Duration (Minutes)",
                min_value=0,
                max_value=600,
                value=60,
                step=5
            )

        with activity_2:
            calories_burned = st.number_input(
                "Calories Burned",
                min_value=0,
                max_value=10000,
                value=500,
                step=10
            )

            training_intensity = st.slider(
                "Training Intensity (1–10)",
                min_value=1,
                max_value=10,
                value=6,
                step=1
            )


        # -----------------------------------------
        # ANALYSE PERFORMANCE
        # -----------------------------------------

        analyse_button = st.button(
            "📈 Analyse Performance",
            use_container_width=True,
            key="analyse_performance_button"
        )

if st.button(
    "📊 See All Reports",
    use_container_width=True,
    key="see_reports"
    ):
    st.switch_page("pages/reports.py")
# =================================================
# ANALYSIS LOGIC
# =================================================

if analyse_button:

    sleep_score = calculate_sleep_score(
        sleep_hours
    )

    hydration_score = calculate_hydration_score(
        water_intake
    )

    vital_score = calculate_vital_score(
        resting_heart_rate,
        oxygen_level,
        systolic_bp,
        diastolic_bp
    )

    performance_score = calculate_performance_score(
        daily_steps,
        workout_minutes,
        calories_burned,
        training_intensity
    )

    recovery_score = limit_score(
        sleep_score * 0.45
        + hydration_score * 0.25
        + vital_score * 0.30
    )

    fatigue_score = limit_score(
        training_intensity * 7
        + max(0, 7 - sleep_hours) * 8
        + max(0, workout_minutes - 90) * 0.15
    )

    fatigue_control = limit_score(
        100 - fatigue_score
    )

    readiness_score = limit_score(
        recovery_score * 0.40
        + vital_score * 0.25
        + hydration_score * 0.15
        + fatigue_control * 0.20
    )

    st.session_state["athlete_analysis"] = {
        "completed": True,
        "recovery": recovery_score,
        "hydration": hydration_score,
        "performance": performance_score,
        "sleep_quality": sleep_score,
        "readiness": readiness_score,
        "fatigue_control": fatigue_control
    }

    health_reports.insert_one({

    "user_name": st.session_state["user"],
    "created_at": datetime.now(),

    # VITALS
    "resting_heart_rate": resting_heart_rate,
    "workout_heart_rate": workout_heart_rate,
    "systolic_bp": systolic_bp,
    "diastolic_bp": diastolic_bp,
    "oxygen_level": oxygen_level,

    # RECOVERY
    "sleep_hours": sleep_hours,
    "water_intake": water_intake,

    # ACTIVITY
    "daily_steps": daily_steps,
    "calories_burned": calories_burned,
    "workout_minutes": workout_minutes,
    "training_intensity": training_intensity,

    # CALCULATED SCORES
    "recovery": recovery_score,
    "hydration": hydration_score,
    "performance": performance_score,
    "sleep_quality": sleep_score,
    "readiness": readiness_score,
    "fatigue_control": fatigue_control
    })

    st.rerun()


# =================================================
# BACK BUTTON
# =================================================

back_column, empty_column = st.columns([1, 5])

with back_column:

    if st.button(
        "← Back to Profile",
        use_container_width=True,
        key="back_to_profile"
    ):
        st.switch_page("pages/profile.py")


# =================================================
# DISCLAIMER
# =================================================

st.caption(
    "This analysis is a general fitness assessment and not "
    "a medical diagnosis. Consult a qualified healthcare "
    "professional for medical concerns."
)