from navigation import show_navigation
import base64

import pymongo
import streamlit as st


# =================================================
# PAGE CONFIGURATION
# =================================================

st.set_page_config(
    page_title="My Profile",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =================================================
# LOAD CSS AND BACKGROUND IMAGE
# =================================================

def load_profile_css(css_file, background_image):
    try:
        with open(background_image, "rb") as image_file:
            encoded_image = base64.b64encode(
                image_file.read()
            ).decode()

        image_url = f"data:image/png;base64,{encoded_image}"

        with open(
            css_file,
            "r",
            encoding="utf-8"
        ) as css:
            style = css.read()

        style = style.replace(
            "PROFILE_BACKGROUND",
            image_url
        )

        st.markdown(
            f"<style>{style}</style>",
            unsafe_allow_html=True
        )

    except FileNotFoundError as error:
        st.error(f"Required file not found: {error}")
        st.stop()


load_profile_css(
    "CSS/pro.css",
    "Images/profile_image.png"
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
# DATABASE CONNECTION
# =================================================

try:
    connection = pymongo.MongoClient(
        st.secrets["MONGO_URI"]
    )

    database = connection["iter"]
    user_table = database["user_info"]

    user_data = user_table.find_one({
        "user_name": username,
        "password": password
    })

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


if not user_data:
    st.error("Your profile could not be found.")
    st.stop()


# =================================================
# PROFILE VISIBILITY STATE
# =================================================

if "show_profile" not in st.session_state:
    st.session_state["show_profile"] = False


# =================================================
# EDIT PROFILE DIALOG
# =================================================

@st.dialog("Edit Profile")
def edit_profile():

    new_username = st.text_input(
        "Username",
        value=user_data.get("user_name", ""),
        key="profile_edit_username"
    )

    new_password = st.text_input(
        "Password",
        value=user_data.get("password", ""),
        type="password",
        key="profile_edit_password"
    )

    new_email = st.text_input(
        "Email Address",
        value=user_data.get("email", ""),
        key="profile_edit_email"
    )

    new_mobile = st.text_input(
        "Mobile Number",
        value=user_data.get("mobile", ""),
        key="profile_edit_mobile"
    )

    new_address = st.text_area(
        "Address",
        value=user_data.get("address", ""),
        key="profile_edit_address"
    )

    gender_options = ["M", "F"]

    current_gender = user_data.get(
        "gender",
        "M"
    )

    new_gender = st.selectbox(
        "Gender",
        gender_options,
        index=(
            gender_options.index(current_gender)
            if current_gender in gender_options
            else 0
        ),
        key="profile_edit_gender"
    )

    try:
        current_age = int(user_data.get("age", 18))
    except (TypeError, ValueError):
        current_age = 18

    new_age = st.number_input(
        "Age",
        min_value=1,
        max_value=100,
        value=current_age,
        key="profile_edit_age"
    )

    blood_groups = [
        "A+",
        "A-",
        "B+",
        "B-",
        "AB+",
        "AB-",
        "O+",
        "O-"
    ]

    current_blood_group = user_data.get(
        "blood_group",
        "A+"
    )

    new_blood_group = st.selectbox(
        "Blood Group",
        blood_groups,
        index=(
            blood_groups.index(current_blood_group)
            if current_blood_group in blood_groups
            else 0
        ),
        key="profile_edit_blood_group"
    )

    if st.button(
        "Save Changes",
        use_container_width=True,
        key="save_profile_changes"
    ):

        cleaned_username = new_username.strip()
        cleaned_password = new_password.strip()
        cleaned_email = new_email.strip()

        if not cleaned_username:
            st.error("Username cannot be empty.")
            return

        if not cleaned_password:
            st.error("Password cannot be empty.")
            return

        if not cleaned_email:
            st.error("Email cannot be empty.")
            return

        duplicate_user = user_table.find_one({
            "user_name": cleaned_username,
            "_id": {
                "$ne": user_data["_id"]
            }
        })

        if duplicate_user:
            st.error("This username already exists.")
            return

        update_result = user_table.update_one(
            {
                "_id": user_data["_id"]
            },
            {
                "$set": {
                    "user_name": cleaned_username,
                    "password": cleaned_password,
                    "email": cleaned_email,
                    "mobile": new_mobile.strip(),
                    "address": new_address.strip(),
                    "gender": new_gender,
                    "age": int(new_age),
                    "blood_group": new_blood_group
                }
            }
        )

        st.session_state["user"] = cleaned_username
        st.session_state["password"] = cleaned_password

        if update_result.modified_count > 0:
            st.success("Profile updated successfully.")
        else:
            st.info("No changes were made.")

        st.rerun()


# =================================================
# PAGE HEADING
# =================================================

st.markdown(
    f"""<div class="welcome-title">
Welcome, {user_data.get("user_name", "")} 👋
</div>

<div class="welcome-subtitle">
Manage your profile and access your AI health services.
</div>""",
    unsafe_allow_html=True
)


# =================================================
# SHOW / HIDE PROFILE BUTTON
# =================================================

button_column, empty_column = st.columns([1, 5])

with button_column:

    profile_button_text = (
        "🙈 Hide Profile"
        if st.session_state["show_profile"]
        else "👤 Show Profile"
    )

    if st.button(
        profile_button_text,
        use_container_width=True,
        key="toggle_profile_button"
    ):
        st.session_state["show_profile"] = (
            not st.session_state["show_profile"]
        )
        st.rerun()


# =================================================
# PAGE COLUMNS
# =================================================

if st.session_state["show_profile"]:

    profile_column, action_column = st.columns(
        [1, 1.5],
        gap="large"
    )

else:

    action_column = st.container()


# =================================================
# PROFILE CARD
# =================================================

if st.session_state["show_profile"]:

    with profile_column:

        profile_html = f"""<div class="profile-card">
<div class="profile-avatar">👤</div>

<div class="profile-name">
{user_data.get("user_name", "")}
</div>

<div class="info-row">
✉️ <b>Email</b><br>
{user_data.get("email", "Not provided")}
</div>

<div class="info-row">
📱 <b>Mobile Number</b><br>
{user_data.get("mobile", "Not provided")}
</div>

<div class="info-row">
🏠 <b>Address</b><br>
{user_data.get("address", "Not provided")}
</div>

<div class="info-row">
⚧ <b>Gender</b><br>
{user_data.get("gender", "Not provided")}
</div>

<div class="info-row">
🎂 <b>Age</b><br>
{user_data.get("age", "Not provided")}
</div>

<div class="info-row">
🩸 <b>Blood Group</b><br>
{user_data.get("blood_group", "Not provided")}
</div>
</div>"""

        st.markdown(
            profile_html,
            unsafe_allow_html=True
        )


# =================================================
# MANAGE PROFILE AND HEALTH SERVICES
# =================================================

with action_column:

    # ---------------------------------------------
    # MANAGE PROFILE
    # ---------------------------------------------

    with st.container(
        border=True,
        key="manage_profile"
    ):

        st.markdown(
            """<div class="manage-profile-heading">
Manage Profile
</div>

<div class="manage-profile-text">
Update your personal information or start an AI-based health analysis.
</div>""",
            unsafe_allow_html=True
        )

        action1, action2 = st.columns(2)

        with action1:

            if st.button(
                "✏️ Edit Profile",
                use_container_width=True,
                key="edit_profile_button"
            ):
                edit_profile()

        with action2:

            if st.button(
                "🤖 AI Health Analysis",
                use_container_width=True,
                key="health_analysis_button"
            ):
                st.switch_page("pages/HealthStatus.py")


    # ---------------------------------------------
    # HEALTH SERVICES
    # ---------------------------------------------

    with st.container(
        border=True,
        key="health_services"
    ):

        st.markdown(
            """<div class="section-heading">
Health Services
</div>""",
            unsafe_allow_html=True
        )

        service1, service2, service3 = st.columns(3)

        with service1:

            st.markdown(
                """<div class="service-card">
<div class="service-icon">📊</div>

<div class="service-title">
Health Reports
</div>

<div class="service-text">
View and track your previous health reports.
</div>
</div>""",
                unsafe_allow_html=True
            )

        with service2:

            st.markdown(
                """<div class="service-card">
<div class="service-icon">💡</div>

<div class="service-title">
Health Tips
</div>

<div class="service-text">
Receive useful health and lifestyle guidance.
</div>
</div>""",
                unsafe_allow_html=True
            )

        with service3:

            st.markdown(
                """<div class="service-card">
<div class="service-icon">🩺</div>

<div class="service-title">
AI Assessment
</div>

<div class="service-text">
Analyse your current health measurements.
</div>
</div>""",
                unsafe_allow_html=True
            )


    # ---------------------------------------------
    # LOGOUT
    # ---------------------------------------------

    if st.button(
        "🚪 Logout",
        use_container_width=True,
        key="logout_button"
    ):
        st.session_state.clear()
        st.switch_page("index.py")