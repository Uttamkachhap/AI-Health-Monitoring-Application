import base64
import re
from pathlib import Path

import pymongo
import streamlit as st


# =================================================
# PAGE CONFIGURATION
# =================================================

st.set_page_config(
    page_title="Create Athlete Account",
    page_icon="🏃",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =================================================
# PROJECT FILE PATHS
# =================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSS_PATH = BASE_DIR / "CSS" / "signup.css"
BACKGROUND_PATH = BASE_DIR / "Images" / "SignUp_image.png"


# =================================================
# LOAD CSS AND BACKGROUND IMAGE
# =================================================

def load_signup_style(css_path: Path, image_path: Path) -> None:
    try:
        encoded_image = base64.b64encode(
            image_path.read_bytes()
        ).decode("utf-8")

        css = css_path.read_text(encoding="utf-8")

        css = css.replace(
            "SIGNUP_BACKGROUND",
            f"data:image/png;base64,{encoded_image}"
        )

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    except FileNotFoundError as error:
        st.error(f"Required file not found: {error}")
        st.stop()


load_signup_style(
    CSS_PATH,
    BACKGROUND_PATH
)


# =================================================
# MONGODB CONNECTION
# =================================================

try:
    connection = pymongo.MongoClient(
        st.secrets["MONGO_URI"]
    )

    # Test the MongoDB connection
    connection.admin.command("ping")

    database = connection["iter"]
    user_table = database["user_info"]

except Exception as error:
    st.error(f"MongoDB connection failed: {error}")
    st.stop()


# =================================================
# VALIDATION FUNCTIONS
# =================================================

def valid_email(email: str) -> bool:
    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(email_pattern, email))


def valid_mobile(mobile: str) -> bool:
    return mobile.isdigit() and len(mobile) == 10


# =================================================
# PAGE LAYOUT
# =================================================

image_space, form_column = st.columns(
    [1.05, 0.95],
    gap="large"
)


# The left column remains empty so the runner is visible.
with image_space:
    st.markdown(
        '<div class="background-space"></div>',
        unsafe_allow_html=True
    )


with form_column:

    with st.container(
        border=False,
        key="signup_card"
    ):

        st.markdown(
            """
            <div class="signup-heading">
                Create Your
                <span>Athlete Account</span>
            </div>

            <div class="heartbeat-divider">
                <span></span>
                <strong>⌁</strong>
                <span></span>
            </div>

            <div class="signup-subtitle">
                Your health journey starts here.
            </div>
            """,
            unsafe_allow_html=True
        )


        # All values are submitted together when the user
        # clicks the Create Account button.
        with st.form(
            key="signup_form",
            clear_on_submit=False
        ):

            username = st.text_input(
                "👤 Username",
                placeholder="Enter your username",
                key="signup_username"
            )

            password = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Create a strong password",
                key="signup_password"
            )

            confirm_password = st.text_input(
                "🔐 Confirm Password",
                type="password",
                placeholder="Enter the password again",
                key="signup_confirm_password"
            )

            email = st.text_input(
                "✉️ Email Address",
                placeholder="Enter your email address",
                key="signup_email"
            )

            mobile = st.text_input(
                "📱 Mobile Number",
                placeholder="Enter a 10-digit mobile number",
                max_chars=10,
                key="signup_mobile"
            )

            address = st.text_area(
                "🏠 Address",
                placeholder="Enter your complete address",
                height=80,
                key="signup_address"
            )

            gender_column, age_column = st.columns(2)

            with gender_column:

                gender = st.selectbox(
                    "⚧ Gender",
                    options=[
                        "Select Gender",
                        "M",
                        "F",
                        "Other"
                    ],
                    key="signup_gender"
                )

            with age_column:

                age = st.number_input(
                    "🎂 Age",
                    min_value=10,
                    max_value=100,
                    value=18,
                    step=1,
                    key="signup_age"
                )

            blood_group = st.selectbox(
                "🩸 Blood Group",
                options=[
                    "Select Blood Group",
                    "A+",
                    "A-",
                    "B+",
                    "B-",
                    "AB+",
                    "AB-",
                    "O+",
                    "O-"
                ],
                key="signup_blood_group"
            )

            terms_accepted = st.checkbox(
                "I confirm that the information entered is correct.",
                key="signup_terms"
            )

            signup_button = st.form_submit_button(
                "🏃 Create Account",
                use_container_width=True
            )


        # =================================================
        # SIGNUP LOGIC
        # =================================================

        if signup_button:

            cleaned_username = username.strip()
            cleaned_password = password.strip()
            cleaned_email = email.strip().lower()
            cleaned_mobile = mobile.strip()
            cleaned_address = address.strip()

            if not cleaned_username:
                st.error("Please enter a username.")

            elif len(cleaned_username) < 3:
                st.error(
                    "Username must contain at least 3 characters."
                )

            elif not cleaned_password:
                st.error("Please enter a password.")

            elif len(cleaned_password) < 6:
                st.error(
                    "Password must contain at least 6 characters."
                )

            elif cleaned_password != confirm_password.strip():
                st.error("Passwords do not match.")

            elif not valid_email(cleaned_email):
                st.error("Please enter a valid email address.")

            elif not valid_mobile(cleaned_mobile):
                st.error(
                    "Mobile number must contain exactly 10 digits."
                )

            elif not cleaned_address:
                st.error("Please enter your address.")

            elif gender == "Select Gender":
                st.error("Please select your gender.")

            elif blood_group == "Select Blood Group":
                st.error("Please select your blood group.")

            elif not terms_accepted:
                st.error(
                    "Please confirm that your information is correct."
                )

            else:
                try:
                    existing_username = user_table.find_one({
                        "user_name": cleaned_username
                    })

                    existing_email = user_table.find_one({
                        "email": cleaned_email
                    })

                    existing_mobile = user_table.find_one({
                        "mobile": cleaned_mobile
                    })

                    if existing_username:
                        st.error(
                            "This username is already registered."
                        )

                    elif existing_email:
                        st.error(
                            "This email address is already registered."
                        )

                    elif existing_mobile:
                        st.error(
                            "This mobile number is already registered."
                        )

                    else:
                        user_table.insert_one({
                            "user_name": cleaned_username,
                            "password": cleaned_password,
                            "email": cleaned_email,
                            "mobile": cleaned_mobile,
                            "address": cleaned_address,
                            "gender": gender,
                            "age": int(age),
                            "blood_group": blood_group
                        })

                        st.success(
                            "Account created successfully!"
                        )

                        st.balloons()

                except Exception as error:
                    st.error(
                        f"Account could not be created: {error}"
                    )


        # =================================================
        # SIGN-IN LINK
        # =================================================

        st.markdown(
            """
            <div class="account-divider">
                <span></span>
                <p>OR</p>
                <span></span>
            </div>

            <div class="signin-message">
                Already have an account?
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Sign In",
            use_container_width=True,
            key="signup_signin_button"
        ):
            st.switch_page("index.py")


# =================================================
# FOOTER
# =================================================

st.markdown(
    """
    <div class="signup-footer">
        Track. Analyse. Improve.
        <span>Your health journey starts today.</span>
    </div>
    """,
    unsafe_allow_html=True
)