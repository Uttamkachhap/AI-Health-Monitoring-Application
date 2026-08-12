import streamlit as st
import pymongo
import base64

st.set_page_config(
    page_title="Health Monitoring Application",
    page_icon="⚕️",
    layout="wide"
)

def set_background(image_path):
    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(
            image_file.read()
        ).decode()

    st.markdown(
        f"""
        <style>

        /* Full-screen background */
        [data-testid="stAppViewContainer"] {{
            background-image: url(
                "data:image/png;base64,{encoded_image}"
            );
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}

        /* Transparent Streamlit header */
        [data-testid="stHeader"] {{
            background: transparent;
        }}

        /* Hide sidebar */
        [data-testid="stSidebar"] {{
            display: none;
        }}

        /* Main page spacing */
        .block-container {{
            padding-top: 4rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }}

        /* Application title */
        .main-title {{
            text-align: center;
            color: #064e7a;
            font-size: 48px;
            font-weight: 800;
            margin-bottom: 5px;
            text-shadow: 1px 1px 3px white;
        }}

        /* Subtitle */
        .subtitle {{
            text-align: center;
            color: #075985;
            font-size: 20px;
            font-weight: 500;
            margin-bottom: 35px;
            text-shadow: 1px 1px 2px white;
        }}

        /* Sign-in heading */
        .signin-heading {{
            text-align: center;
            color: #075985;
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 15px;
        }}

        /* Input labels */
        div[data-testid="stTextInput"] label p {{
            color: #075985;
            font-weight: bold;
            font-size: 16px;
        }}

        /* Input fields */
        div[data-testid="stTextInput"] input {{
            background-color: rgba(255, 255, 255, 0.88);
            color: #111827;
            border: 1px solid #0284c7;
            border-radius: 10px;
            height: 45px;
        }}

        div[data-testid="stTextInput"] input:focus {{
            border: 2px solid #0369a1;
        }}

        /* Buttons */
        div.stButton > button {{
            background-color: #0284c7;
            color: white;
            border: none;
            border-radius: 10px;
            height: 46px;
            font-size: 15px;
            font-weight: bold;
            transition: 0.3s;
        }}

        div.stButton > button:hover {{
            background-color: #075985;
            color: white;
            border: none;
            transform: scale(1.02);
        }}

        /* Success message */
        div[data-testid="stAlert"] {{
            border-radius: 10px;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )


# Change the path if your image name is different
set_background("Images/index_image.png")


# ---------------- MONGODB CONNECTION ----------------

try:
    conn = pymongo.MongoClient(st.secrets["MONGO_URI"])

    mydb = conn["iter"]
    table = mydb["user_info"]

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


# ---------------- PAGE TITLE ----------------

st.markdown(
    """
    <div class="main-title">
        ⚕️ Health monitoring Applications
    </div>

    <div class="subtitle">
        Smart Health Monitoring and Management System
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------- SIGN-IN FORM ----------------

left, center, right = st.columns([1.4, 1, 1.4])

with center:

    st.markdown(
        """
        <div class="signin-heading">
            🔐 Sign In
        </div>
        """,
        unsafe_allow_html=True
    )

    t1 = st.text_input(
        "👤 USER NAME",
        placeholder="Enter your username",
        key="signin_username"
    )

    t2 = st.text_input(
        "🔒 PASSWORD",
        type="password",
        placeholder="Enter your password",
        key="signin_password"
    )

    button1, button2 = st.columns(2)

    with button1:
        signin = st.button(
            "SIGN IN",
            use_container_width=True
        )

    with button2:
        signup = st.button(
            "SIGN UP",
            use_container_width=True
        )


# ---------------- SIGN-IN LOGIC ----------------

if signin:

    username = t1.strip()
    password = t2.strip()

    if username == "":
        st.error("Please enter your username.")

    elif password == "":
        st.error("Please enter your password.")

    else:
        try:
            user = table.find_one({
                "user_name": username,
                "password": password
            })

            if user:
                st.session_state["user"] = user["user_name"]
                st.session_state["password"] = user["password"]

                st.success("Successfully signed in.")

                st.switch_page("pages/profile.py")

            else:
                st.error("Invalid username or password.")

        except Exception as error:
            st.error(f"Login failed: {error}")


# ---------------- SIGN-UP NAVIGATION ----------------

if signup:
    st.switch_page("pages/SignUp.py")