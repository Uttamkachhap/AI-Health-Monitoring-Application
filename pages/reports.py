from navigation import show_navigation
from ML.performance_trend import predict_performance_trend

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
    page_title="My Health Reports",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =================================================
# LOAD CSS
# =================================================

BASE_DIR = Path(__file__).resolve().parent.parent
CSS_PATH = BASE_DIR / "CSS" / "reports.css"

try:
    css = CSS_PATH.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

except FileNotFoundError:
    st.error("reports.css file not found.")
    st.stop()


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


# =================================================
# DATABASE CONNECTION
# =================================================

try:
    connection = pymongo.MongoClient(
        st.secrets["MONGO_URI"]
    )

    database = connection["iter"]

    health_reports = database["health_reports"]

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


# =================================================
# GET LOGGED-IN USER REPORTS
# =================================================

try:
    reports = list(
        health_reports.find(
            {
                "user_name": username
            }
        ).sort(
            "created_at",
            -1
        )
    )

except Exception as error:
    st.error(f"Unable to load reports: {error}")
    st.stop()


# =================================================
# PERFORMANCE TREND ML MODEL
# =================================================

trend_result = predict_performance_trend(
    reports
)


# =================================================
# RADAR CHART FUNCTION
# =================================================

def create_radar_chart(report):

    labels = [
        "Recovery",
        "Hydration",
        "Performance",
        "Sleep",
        "Readiness",
        "Fatigue Control"
    ]

    values = [
        report.get("recovery", 0),
        report.get("hydration", 0),
        report.get("performance", 0),
        report.get("sleep_quality", 0),
        report.get("readiness", 0),
        report.get("fatigue_control", 0)
    ]

    total_categories = len(labels)

    angles = [
        i / total_categories * 2 * math.pi
        for i in range(total_categories)
    ]

    # Close spider shape
    values += values[:1]
    angles += angles[:1]

    figure, axis = plt.subplots(
        figsize=(5, 5),
        subplot_kw={"polar": True}
    )

    figure.patch.set_alpha(0)
    axis.set_facecolor("none")

    axis.set_theta_offset(
        math.pi / 2
    )

    axis.set_theta_direction(
        -1
    )

    axis.set_xticks(
        angles[:-1]
    )

    axis.set_xticklabels(
        labels,
        fontsize=9,
        fontweight="bold"
    )

    axis.tick_params(
        axis="x",
        colors="#075985",
        pad=12
    )

    axis.set_ylim(
        0,
        100
    )

    axis.set_yticks(
        [20, 40, 60, 80, 100]
    )

    axis.set_yticklabels(
        ["20", "40", "60", "80", "100"],
        fontsize=7
    )

    axis.tick_params(
        axis="y",
        colors="#64748b"
    )

    axis.grid(
        alpha=0.30
    )

    axis.plot(
        angles,
        values,
        linewidth=2.5,
        marker="o"
    )

    axis.fill(
        angles,
        values,
        alpha=0.20
    )

    figure.tight_layout()

    return figure


# =================================================
# FORMAT DATE FUNCTION
# =================================================

def format_report_date(created_at):

    if isinstance(
        created_at,
        datetime
    ):
        return created_at.strftime(
            "%d %b %Y • %I:%M %p"
        )

    return str(
        created_at
    )


# =================================================
# PAGE HEADER
# =================================================

st.markdown(
    f"""<div class="reports-title">
📊 My Health Reports
</div>

<div class="reports-subtitle">
Review your health, recovery and athletic performance history, {username}.
</div>""",
    unsafe_allow_html=True
)


# =================================================
# NO REPORTS
# =================================================

if len(reports) == 0:

    st.markdown(
        """<div class="empty-report-card">

<div class="empty-icon">
📋
</div>

<div class="empty-title">
No Reports Yet
</div>

<div class="empty-text">
Complete your first athlete health analysis to create a report.
</div>

</div>""",
        unsafe_allow_html=True
    )

    if st.button(
        "🏃 Start Health Analysis",
        use_container_width=True,
        key="start_analysis"
    ):
        st.switch_page(
            "pages/HealthStatus.py"
        )

    st.stop()


# =================================================
# SUMMARY VALUES
# =================================================

total_reports = len(
    reports
)

latest_report = reports[0]

latest_recovery = latest_report.get(
    "recovery",
    0
)

latest_readiness = latest_report.get(
    "readiness",
    0
)

latest_performance = latest_report.get(
    "performance",
    0
)


# =================================================
# TOP SUMMARY CARDS
# =================================================

summary1, summary2, summary3, summary4 = st.columns(
    4
)


with summary1:

    with st.container(
        border=True,
        key="summary_total"
    ):

        st.markdown(
            f"""<div class="summary-icon">
📋
</div>

<div class="summary-number">
{total_reports}
</div>

<div class="summary-label">
Total Reports
</div>""",
            unsafe_allow_html=True
        )


with summary2:

    with st.container(
        border=True,
        key="summary_recovery"
    ):

        st.markdown(
            f"""<div class="summary-icon">
💚
</div>

<div class="summary-number">
{latest_recovery:.0f}%
</div>

<div class="summary-label">
Latest Recovery
</div>""",
            unsafe_allow_html=True
        )


with summary3:

    with st.container(
        border=True,
        key="summary_readiness"
    ):

        st.markdown(
            f"""<div class="summary-icon">
⚡
</div>

<div class="summary-number">
{latest_readiness:.0f}%
</div>

<div class="summary-label">
Training Readiness
</div>""",
            unsafe_allow_html=True
        )


with summary4:

    with st.container(
        border=True,
        key="summary_performance"
    ):

        st.markdown(
            f"""<div class="summary-icon">
🏃
</div>

<div class="summary-number">
{latest_performance:.0f}%
</div>

<div class="summary-label">
Performance
</div>""",
            unsafe_allow_html=True
        )


# =================================================
# AI PERFORMANCE TREND
# =================================================

st.markdown(
    """<div class="section-title">
🤖 AI Performance Trend
</div>""",
    unsafe_allow_html=True
)


with st.container(
    border=True,
    key="performance_trend_card"
):

    if trend_result["trend"] == "Not Enough Data":

        st.info(
            "At least 5 health reports are required "
            "before the performance trend model can make a prediction."
        )

    else:

        trend = trend_result["trend"]

        predicted_score = trend_result[
            "predicted_score"
        ]

        change_rate = trend_result[
            "change_rate"
        ]


        # -----------------------------------------
        # TREND ICON + MESSAGE
        # -----------------------------------------

        if trend == "Improving":

            trend_icon = "📈"

            trend_message = (
                "Your recent performance pattern "
                "is showing improvement."
            )

        elif trend == "Declining":

            trend_icon = "📉"

            trend_message = (
                "Your recent performance pattern "
                "is declining. Recovery and training "
                "load may need attention."
            )

        else:

            trend_icon = "➡️"

            trend_message = (
                "Your recent performance pattern "
                "is relatively stable."
            )


        st.markdown(
            f"""<div class="trend-message">
{trend_icon} {trend_message}
</div>""",
            unsafe_allow_html=True
        )


        trend1, trend2, trend3 = st.columns(
            3
        )


        with trend1:

            st.metric(
                "Performance Trend",
                f"{trend_icon} {trend}"
            )


        with trend2:

            st.metric(
                "Predicted Next Score",
                f"{predicted_score:.1f}%"
            )


        with trend3:

            st.metric(
                "Change Per Report",
                f"{change_rate:+.2f}"
            )


# =================================================
# LATEST REPORT TITLE
# =================================================

st.markdown(
    """<div class="section-title">
Latest Report
</div>""",
    unsafe_allow_html=True
)


# =================================================
# LATEST REPORT CARD
# =================================================

with st.container(
    border=True,
    key="latest_report_card"
):

    latest_date = format_report_date(
        latest_report.get(
            "created_at",
            ""
        )
    )

    st.markdown(
        f"""<div class="report-header">
<div>
<div class="report-title">
Latest Performance Analysis
</div>

<div class="report-date">
📅 {latest_date}
</div>
</div>

<div class="latest-badge">
LATEST
</div>
</div>""",
        unsafe_allow_html=True
    )


    latest_col1, latest_col2 = st.columns(
        [1, 1.2]
    )


    # ---------------------------------------------
    # LATEST SCORES
    # ---------------------------------------------

    with latest_col1:

        metric1, metric2 = st.columns(
            2
        )


        with metric1:

            st.metric(
                "Recovery",
                f"{latest_report.get('recovery', 0):.0f}%"
            )

            st.metric(
                "Performance",
                f"{latest_report.get('performance', 0):.0f}%"
            )

            st.metric(
                "Sleep Quality",
                f"{latest_report.get('sleep_quality', 0):.0f}%"
            )


        with metric2:

            st.metric(
                "Hydration",
                f"{latest_report.get('hydration', 0):.0f}%"
            )

            st.metric(
                "Readiness",
                f"{latest_report.get('readiness', 0):.0f}%"
            )

            st.metric(
                "Fatigue Control",
                f"{latest_report.get('fatigue_control', 0):.0f}%"
            )


    # ---------------------------------------------
    # LATEST RADAR CHART
    # ---------------------------------------------

    with latest_col2:

        figure = create_radar_chart(
            latest_report
        )

        st.pyplot(
            figure,
            use_container_width=True
        )

        plt.close(
            figure
        )


# =================================================
# PREVIOUS REPORTS
# =================================================

st.markdown(
    """<div class="section-title">
Previous Reports
</div>""",
    unsafe_allow_html=True
)


# Skip first report because it is already shown above

for report_number, report in enumerate(
    reports[1:],
    start=2
):

    report_date = format_report_date(
        report.get(
            "created_at",
            ""
        )
    )


    with st.container(
        border=True,
        key=f"report_card_{report_number}"
    ):

        top1, top2 = st.columns(
            [4, 1]
        )


        # -----------------------------------------
        # REPORT HEADER
        # -----------------------------------------

        with top1:

            st.markdown(
                f"""<div class="old-report-title">
Report #{report_number}
</div>

<div class="report-date">
📅 {report_date}
</div>""",
                unsafe_allow_html=True
            )


        # -----------------------------------------
        # REPORT STATUS
        # -----------------------------------------

        with top2:

            readiness = report.get(
                "readiness",
                0
            )


            if readiness >= 80:

                status = "Excellent"

            elif readiness >= 60:

                status = "Good"

            elif readiness >= 40:

                status = "Moderate"

            else:

                status = "Needs Recovery"


            st.markdown(
                f"""<div class="report-status">
{status}
</div>""",
                unsafe_allow_html=True
            )


        # -----------------------------------------
        # QUICK VALUES
        # -----------------------------------------

        value1, value2, value3 = st.columns(
            3
        )


        with value1:

            st.metric(
                "Recovery",
                f"{report.get('recovery', 0):.0f}%"
            )


        with value2:

            st.metric(
                "Readiness",
                f"{report.get('readiness', 0):.0f}%"
            )


        with value3:

            st.metric(
                "Performance",
                f"{report.get('performance', 0):.0f}%"
            )


        # =========================================
        # FULL REPORT
        # =========================================

        with st.expander(
            "📊 View Full Report"
        ):

            details1, details2 = st.columns(
                [1, 1]
            )


            # -------------------------------------
            # RAW HEALTH DATA
            # -------------------------------------

            with details1:

                st.markdown(
                    "### ❤️ Vital Signs"
                )

                st.write(
                    "Resting Heart Rate:",
                    report.get(
                        "resting_heart_rate",
                        "N/A"
                    ),
                    "BPM"
                )

                st.write(
                    "Workout Heart Rate:",
                    report.get(
                        "workout_heart_rate",
                        "N/A"
                    ),
                    "BPM"
                )

                st.write(
                    "Blood Pressure:",
                    f"{report.get('systolic_bp', 'N/A')}"
                    f"/{report.get('diastolic_bp', 'N/A')}"
                )

                st.write(
                    "Oxygen Saturation:",
                    report.get(
                        "oxygen_level",
                        "N/A"
                    ),
                    "%"
                )


                st.markdown(
                    "### 🌙 Recovery & Hydration"
                )

                st.write(
                    "Sleep Hours:",
                    report.get(
                        "sleep_hours",
                        "N/A"
                    )
                )

                st.write(
                    "Water Intake:",
                    report.get(
                        "water_intake",
                        "N/A"
                    ),
                    "L"
                )


                st.markdown(
                    "### 🏃 Training Activity"
                )

                st.write(
                    "Daily Steps:",
                    report.get(
                        "daily_steps",
                        "N/A"
                    )
                )

                st.write(
                    "Calories Burned:",
                    report.get(
                        "calories_burned",
                        "N/A"
                    )
                )

                st.write(
                    "Workout Duration:",
                    report.get(
                        "workout_minutes",
                        "N/A"
                    ),
                    "minutes"
                )

                st.write(
                    "Training Intensity:",
                    report.get(
                        "training_intensity",
                        "N/A"
                    ),
                    "/ 10"
                )


            # -------------------------------------
            # REPORT RADAR CHART
            # -------------------------------------

            with details2:

                figure = create_radar_chart(
                    report
                )

                st.pyplot(
                    figure,
                    use_container_width=True
                )

                plt.close(
                    figure
                )


# =================================================
# NAVIGATION
# =================================================

st.markdown(
    "<br>",
    unsafe_allow_html=True
)

navigation1, navigation2, empty = st.columns(
    [1, 1, 3]
)


with navigation1:

    if st.button(
        "← Health Analysis",
        use_container_width=True,
        key="back_health_analysis"
    ):

        st.switch_page(
            "pages/HealthStatus.py"
        )


with navigation2:

    if st.button(
        "🏠 Profile",
        use_container_width=True,
        key="back_profile"
    ):

        st.switch_page(
            "pages/profile.py"
        )


# =================================================
# DISCLAIMER
# =================================================

st.caption(
    "Performance predictions are generated from your saved "
    "fitness data and are intended for general athletic tracking. "
    "They are not medical diagnoses."
)