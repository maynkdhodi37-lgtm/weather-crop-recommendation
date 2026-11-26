
import streamlit as st
import requests

st.set_page_config(
    page_title="Login",
    page_icon="🔐",
    layout="centered"
)

API_BASE_URL = "http://127.0.0.1:5000/api"
LOGIN_URL = f"{API_BASE_URL}/auth/login"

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

st.title("🔐 Login")
st.write("Login to access the Crop Recommendation System.")
st.divider()


if st.session_state.logged_in or st.session_state.admin_logged_in:

    st.success("You are already logged in.")

    if st.session_state.admin_logged_in:
        if st.button("Go to Admin Dashboard"):
            st.switch_page("pages/admin_dashboard.py")
    else:
        if st.button("Go to User Dashboard"):
            st.switch_page("app.py")

else:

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
            "Login",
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
                st.error("Invalid response received from the server.")


st.divider()

st.write("Don't have an account yet?")
col1,col2 = st.columns(2)
with col1:
    if st.button("Create New Account"):
        st.switch_page("pages/register.py")
with col2:
    if st.button("← Back to Home"):
        st.switch_page("pages/home.py")
