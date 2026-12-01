
import streamlit as st
import requests
from pathlib import Path

# Page Configuration
st.set_page_config(
    page_title="Login | Crop Recommendation",
    page_icon="🔐",
    layout="centered"
)

# Load CSS
CSS_FILE = Path(__file__).parent.parent / "assets" / "style.css"

if CSS_FILE.exists():
    with open(CSS_FILE, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

# Login Page Specific Styling
st.markdown(
    """
    <style>
        .block-container {
        max-width: 650px !important;
        padding-top: 2rem !important;
        padding-bottom: 0.5rem !important;
        }

        [data-testid="stForm"] {
            padding: 18px 24px !important;
            margin: 8px 0 !important;
        }

        [data-testid="stForm"] [data-testid="stVerticalBlock"] {
            gap: 0.55rem !important;
        }

        .stTextInput input {
            min-height: 40px !important;
        }

        .stButton > button,
        [data-testid="stFormSubmitButton"] button {
            min-height: 42px !important;
        }

        hr {
            margin: 10px 0 !important;
        }

        @media (max-width: 768px) {
            .block-container {
                max-width: 100% !important;
                padding: 0.5rem 1rem !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Hide sidebar on Login page
st.markdown(
    """
    <style>
        section[data-testid="stSidebar"] {
            display: none !important;
        }

        button[data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }

        [data-testid="stSidebarNav"] {
            display: none !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# API Configuration
API_BASE_URL = "http://127.0.0.1:5000/api"
LOGIN_URL = f"{API_BASE_URL}/auth/login"

# Session State
if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "admin" not in st.session_state:
    st.session_state.admin = None

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

# Login Header

st.markdown(
    """
    <div style="text-align:center; padding:5px 0 8px;">
        <div style="font-size:38px; line-height:1.2;">🌱</div>
        <h1 style="color:#14532d; margin:5px 0; font-size:30px;">
            Welcome Back
        </h1>
        <p style="color:#64748b; font-size:14px; margin:4px 0;">
            Weather-Based Crop Recommendation System
        </p>
        <p style="color:#64748b; font-size:13px; margin:4px 0;">
            Login to continue to your account
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


st.divider()

# Check Login Status
if st.session_state.logged_in or st.session_state.admin_logged_in:

    st.success("You are already logged in.")

    if st.session_state.admin_logged_in:

        if st.button("Go to Admin Dashboard", use_container_width=True):
            st.switch_page("pages/admin_dashboard.py")

    else:

        if st.button("Go to User Dashboard", use_container_width=True):
            st.switch_page("app.py")

# Login Form
else:

    st.markdown("### 🔐 Account Login")

    with st.form("login_form"):

        email = st.text_input(
            "Email Address",
            placeholder="Enter your registered email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )

        login_button = st.form_submit_button(
            "Login to Account",
            use_container_width=True
        )

    if login_button:

        email = email.strip().lower()

        if not email or not password:

            st.error("Please enter both email and password.")

        else:

            try:

                response = st.session_state.api_session.post(
                    LOGIN_URL,
                    json={
                        "email": email,
                        "password": password
                    },
                    timeout=10
                )

                result = response.json()

                if response.ok and result.get("success"):

                    role = result.get("role")

                    if role == "admin":

                        st.session_state.logged_in = False
                        st.session_state.user = None

                        st.session_state.admin_logged_in = True
                        st.session_state.admin = result.get("admin")

                        st.success("Admin login successful!")

                        st.switch_page(
                            "pages/admin_dashboard.py"
                        )

                    elif role == "user":

                        st.session_state.admin_logged_in = False
                        st.session_state.admin = None

                        st.session_state.logged_in = True
                        st.session_state.user = result.get("user")

                        st.success("User login successful!")

                        st.switch_page("app.py")

                    else:

                        st.error("Unknown account role received.")

                else:

                    st.error(
                        result.get(
                            "message",
                            "Invalid email or password."
                        )
                    )

            except requests.exceptions.RequestException:

                st.error(
                    "Unable to connect to backend. "
                    "Please start the Flask server."
                )

            except ValueError:

                st.error(
                    "Invalid response received from the server."
                )

# Navigation Buttons
st.divider()

st.markdown(
    "<p style='text-align:center;color:#64748b;'>"
    "Don't have an account yet?"
    "</p>",
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    if st.button("Create Account", use_container_width=True):
        st.switch_page("pages/register.py")

with col2:

    if st.button("← Back to Home", use_container_width=True):
        st.switch_page("pages/home.py")

# Footer
st.markdown(
    """
    <div style="
        text-align:center;
        padding:25px 0 10px;
        color:#64748b;
        font-size:12px;">
        Weather-Based Crop Recommendation System<br>
        BCA Academic Project
    </div>
    """,
    unsafe_allow_html=True
)
