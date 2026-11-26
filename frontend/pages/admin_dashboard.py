import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin Dashboard",
    page_icon="🛡️",
    layout="wide"
)

API_BASE_URL = "http://127.0.0.1:5000/api"

VERIFY_URL = f"{API_BASE_URL}/admin/verify"
DASHBOARD_URL = f"{API_BASE_URL}/admin/dashboard"
LOGOUT_URL = f"{API_BASE_URL}/admin/logout"


# Check API session
if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session

st.title("🛡️ Admin Dashboard")
st.divider()

try:
    # Verify admin session
    verify_response = api_session.get(
        VERIFY_URL,
        timeout=10
    )

    if not verify_response.ok:
        st.error("Admin authentication required. Please log in first.")
        st.stop()

    admin_data = verify_response.json().get("admin", {})

    st.subheader(f"Welcome, {admin_data.get('name', 'Admin')}")

    # Admin management navigation
    st.divider()
    st.subheader("⚙️ Admin Management")

    nav_col1, nav_col2, nav_col3, nav_col4 = st.columns(4)

    with nav_col1:
        if st.button("Manage Crops", use_container_width=True):
            st.switch_page("pages/admin_crops.py")

    with nav_col2:
        if st.button("Manage Users", use_container_width=True):
            st.switch_page("pages/admin_users.py")

    with nav_col3:
        if st.button("Manage Predictions", use_container_width=True):
            st.switch_page("pages/admin_predictions.py")

    with nav_col4:
        if st.button("Refresh Dashboard", use_container_width=True):
            st.rerun()

    st.divider()

    # Fetch dashboard data
    response = api_session.get(
        DASHBOARD_URL,
        timeout=10
    )

    result = response.json()

    if not response.ok or not result.get("success"):
        st.error(result.get("message", "Unable to load dashboard."))
        st.stop()

    dashboard = result.get("dashboard", {})

    # Dashboard statistics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Users",
        dashboard.get("total_users", 0)
    )

    col2.metric(
        "Total Admins",
        dashboard.get("total_admins", 0)
    )

    col3.metric(
        "Total Crops",
        dashboard.get("total_crops", 0)
    )

    col4.metric(
        "Total Predictions",
        dashboard.get("total_predictions", 0)
    )

    st.divider()

    # Recent predictions
    st.subheader("📊 Recent Predictions")

    recent_predictions = dashboard.get(
        "recent_predictions", []
    )

    if recent_predictions:
        df = pd.DataFrame(recent_predictions)

        df = df.rename(columns={
            "id": "Prediction ID",
            "recommended_crop": "Recommended Crop",
            "confidence": "Confidence",
            "created_at": "Date",
            "user_name": "User Name",
            "user_email": "User Email"
        })

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No predictions available yet.")

    st.divider()

    # Logout
    if st.button("🚪 Admin Logout", type="primary"):
        logout_response = api_session.post(
            LOGOUT_URL,
            timeout=10
        )

        if logout_response.ok:
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.admin = None
            st.session_state.admin_logged_in = False

            st.success("Admin logged out successfully.")
            st.switch_page("pages/home.py")
        else:
            st.error("Unable to log out. Please try again.")

except requests.exceptions.RequestException:
    st.error(
        "Unable to connect to Flask backend. "
        "Please make sure the backend is running."
    )

except ValueError:
    st.error("Invalid response received from the backend.")
