
import streamlit as st
import requests

API_BASE_URL = "http://127.0.0.1:5000/api"
ADMIN_LOGIN_URL = f"{API_BASE_URL}/auth/admin-login"

# Initialize separate admin session
if "admin_api_session" not in st.session_state:
    st.session_state.admin_api_session = requests.Session()

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

if "admin" not in st.session_state:
    st.session_state.admin = None

st.set_page_config(
    page_title="Admin Login",
    page_icon="🔐",
    layout="centered"
)

st.title("🔐 Admin Login")
st.write("Sign in to access the administration panel.")

st.divider()

if st.session_state.admin_logged_in:
    st.success("Admin is already logged in.")

    if st.button("Open Admin Dashboard", use_container_width=True):
        st.switch_page("pages/admin/dashboard.py")

else:
    with st.form("admin_login_form"):
        email = st.text_input(
            "Admin Email",
            placeholder="Enter admin email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter admin password"
        )

        login_button = st.form_submit_button(
            "Admin Login",
            use_container_width=True
        )

    if login_button:
        email = email.strip().lower()

        if not email or not password:
            st.error("Please enter both email and password.")

        else:
            try:
                response = st.session_state.admin_api_session.post(
                    ADMIN_LOGIN_URL,
                    json={
                        "email": email,
                        "password": password
                    },
                    timeout=10
                )

                result = response.json()

                if response.ok and result.get("success"):
                    st.session_state.admin_logged_in = True
                    st.session_state.admin = result.get("admin")

                    st.success("Admin login successful!")

                    st.switch_page("pages/admin/dashboard.py")

                else:
                    st.error(
                        result.get(
                            "message",
                            "Invalid admin email or password."
                        )
                    )

            except requests.exceptions.RequestException:
                st.error(
                    "Cannot connect to Flask backend. "
                    "Please start the backend server."
                )

            except ValueError:
                st.error("Invalid response received from server.")

st.divider()

if st.button("← Back to Home"):
    st.switch_page("pages/home.py")