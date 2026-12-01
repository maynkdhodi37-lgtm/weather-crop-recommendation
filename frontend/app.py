import streamlit as st
import requests

from pathlib import Path
st.set_page_config(
    page_title="Weather Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)

CSS_FILE = Path(__file__).parent / "assets" / "style.css"

if CSS_FILE.exists():
    with open(CSS_FILE,"r",encoding="utf-8") as file:
        css = file.read()
        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html = True
        ) 

# Main Application Layout Styling
st.markdown(
    """
    <style>
        .block-container {
            max-width: 1500px !important;
            width: 95% !important;
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
            padding-left: 2rem !important;
            padding-right: 2rem !important;
        }

        @media (max-width: 768px) {
            .block-container {
                width: 100% !important;
                padding: 1.5rem 1rem !important;
            }
        }

/* Keep Logout button at the bottom of sidebar */
section[data-testid="stSidebar"] div[data-testid="stButton"] {
    position: fixed !important;
    bottom: 25px !important;
    left: 24px !important;
    width: 250px !important;
    z-index: 999 !important;
}

section[data-testid="stSidebar"] div[data-testid="stButton"] button {
    width: 100% !important;
    min-height: 44px !important;
    border-radius: 10px !important;
    background: #166534 !important;
    color: white !important;
    border: none !important;
    font-weight: 600 !important;
}

    </style>
    """,
    unsafe_allow_html=True
)


if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None


BASH_API_URL = "http://127.0.0.1:5000/api"

LOGIN_URL = f"{BASH_API_URL}/auth/login"
LOGOUT_URL = f"{BASH_API_URL}/auth/logout"
PREDICTION_URL = f"{BASH_API_URL}/predict"
HISTORY_URL = f"{BASH_API_URL}/history"

# public home pages
if not st.session_state.logged_in:
    st.switch_page("pages/home.py")

    # with st.form("login_form"):
    #     email = st.text_input("Email")
    #     password = st.text_input("Password",type="password")

    #     login_button = st.form_submit_button("Login",use_container_width=True)

    # if login_button:
    #     try:
    #         response = st.session_state.api_session.post(
    #             LOGIN_URL,
    #             json={
    #                 "email":email,
    #                 "password":password
    #             },
    #             timeout=10
    #         )
    #         result = response.json()

    #         if response.ok and result.get("success"):
    #             st.session_state.logged_in = True
    #             st.session_state.user = result.get("user")
    #             st.success("Login Successfull.")
    #             st.rerun()
    #         else:
    #             st.error(result.get("message","Login Failed."))
    #     except requests.exceptions.RequestException as error:
    #         st.error(f"Login API error : {error}")
    # st.stop()

user = st.session_state.user

if not user:
    st.session_state.logged_in = False
    st.switch_page("pages/home.py")

st.sidebar.title("👤 User Account")
st.sidebar.write(f"Welcome, {user['name']}")

if st.sidebar.button("Logout"):
    try:
        st.session_state.api_session.post(LOGOUT_URL,timeout=10)
    finally:
        st.session_state.api_session.close()
        st.session_state.api_session = requests.Session()
        st.session_state.logged_in = False
        st.session_state.user = None
        st.rerun()


st.title("🌱 Weather-Based Crop Recommendation System")

# Sidebar Navigation

st.sidebar.markdown("---")
selected_page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Crop Prediction", "Prediction History","Profile"]
)

st.markdown("---")

if selected_page == "Dashboard":
    from pages.dashboard import show_dashboard
    show_dashboard()
    st.stop()

elif selected_page == "Prediction History":
    from pages.history import show_history
    show_history()
    st.stop()

elif selected_page == "Profile":
    from pages.profile import show_profile
    show_profile()
    st.stop()


st.subheader("Machine Learning Based Crop Recommendation")

st.write(
    "Enter soil and weather conditions to predict a suitable crop "
    "using the trained Random Forest model."
)

st.markdown("---")

st.header("🌾 Crop Prediction")

with st.form("crop_prediction_form"):
    col1, col2 = st.columns(2)

    with col1:
        st.write("🌱 Soil Parameters")

        N = st.number_input(
            "Nitrogen (N)",
            min_value=0.0,
            max_value=140.0,
            value=90.0
        )

        P = st.number_input(
            "Phosphorus (P)",
            min_value=0.0,
            max_value=145.0,
            value=42.0
        )

        K = st.number_input(
            "Potassium (K)",
            min_value=0.0,
            max_value=205.0,
            value=43.0
        )

        ph = st.number_input(
            "soil Ph",
            min_value=0.0,
            max_value=14.0,
            value=6.50,
            step=0.1
        )
    with col2:
        st.write("🌦️ Weather Parameters")

        temperature = st.number_input(
            "Temperature (°C)",
            min_value=10.0,
            max_value=60.0,
            value=20.88
        )
        humidity = st.number_input(
            "Humidity (%)",
            min_value=0.0,
            max_value=100.0,
            value= 82.0
        )

        rainfall = st.number_input(
            "Rainfall (dataset units)",
            min_value=0.0,
            max_value=500.0,
            value=202.94
        )
    predict_button = st.form_submit_button("🔍 Predict Crop",use_container_width=True)

if predict_button:

    input_data = {
        "N" : N,
        "P" : P,
        "K" : K,
        "temperature" : temperature,
        "humidity" : humidity,
        "ph" : ph,
        "rainfall" : rainfall
    }

    try:
        response = st.session_state.api_session.post(
            PREDICTION_URL,
            json=input_data,
            timeout=10
        )
        result = response.json()
        if not response.ok:
            st.error(f"API Error ({response.status_code})")
            st.json(result)

        elif result.get("success"):
            crop = result.get("predicted_crop")

            st.success(f"🌾 Predicted Crop :- {str(crop).title()}")

            # st.write("** Input Values :- **")
            # st.json(input_data)
        else:
            st.error(result.get("message","Crop Prediction Failed."))
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to Flask. "
            "Make sure the backend is running on port 5000.")

    except requests.exceptions.Timeout:
        st.error("The prediction request timed out.")

    except requests.exceptions.RequestException as error:
        st.error(f"API Request Failed : {error}")

    except ValueError:
        st.error("The API retured an Invalid JSON Response.")
st.markdown("---")

st.caption(
    "Weather-Based Crop Recommendation System | BCA Semester 5"
)
