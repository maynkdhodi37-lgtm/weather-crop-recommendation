
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin Dashboard | Crop Recommendation",
    page_icon="🛡️",
    layout="wide"
)

# Admin Dashboard Styling
st.markdown(
    """
    <style>
        .block-container {
            max-width: 1500px !important;
            width: 95% !important;
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
        }

        .admin-hero {
            background: linear-gradient(120deg, #103f2b, #166534);
            padding: 30px 34px;
            border-radius: 17px;
            color: white;
            margin: 10px 0 25px 0;
            box-shadow: 0 5px 18px rgba(16, 63, 43, 0.14);
        }

        .admin-hero h2 {
            color: white !important;
            font-size: 28px !important;
            margin: 0 0 9px 0 !important;
        }

        .admin-hero p {
            color: #e2f5e9 !important;
            font-size: 15px;
            margin: 0;
        }

        .section-heading {
            color: #14532d;
            font-size: 22px;
            font-weight: 700;
            margin: 18px 0 14px 0;
        }

        [data-testid="stMetric"] {
            background: white;
            border: 1px solid #dce9df;
            border-radius: 14px;
            padding: 20px;
            min-height: 115px;
            box-shadow: 0 3px 12px rgba(0,0,0,0.04);
        }

        [data-testid="stMetricLabel"] {
            color: #64748b !important;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: #14532d !important;
            font-weight: 750;
        }

        .stButton > button {
            min-height: 45px;
            border-radius: 9px;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid #dce9df;
            border-radius: 12px;
            overflow: hidden;
        }

        @media (max-width: 768px) {
            .block-container {
                width: 100% !important;
                padding: 1.5rem 1rem !important;
            }

            .admin-hero {
                padding: 22px;
            }
        }
        .admin-hero h2 {
        border-left: none !important;
        padding-left: 0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

API_BASE_URL = "http://127.0.0.1:5000/api"

VERIFY_URL = f"{API_BASE_URL}/admin/verify"
DASHBOARD_URL = f"{API_BASE_URL}/admin/dashboard"
LOGOUT_URL = f"{API_BASE_URL}/admin/logout"

# Initialize API session
if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session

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
    admin_name = admin_data.get("name", "Admin")

    # Welcome banner
    st.markdown(
        f"""
        <div class="admin-hero">
            <h2>🛡️ Admin Control Center</h2>
            <p>
                Welcome, {admin_name}. Manage users, crops,
                predictions and system information from one place.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Management navigation
    st.markdown(
        '<div class="section-heading">⚙️ Admin Management</div>',
        unsafe_allow_html=True
    )

    nav_col1, nav_col2, nav_col3, nav_col4 = st.columns(4)

    with nav_col1:
        if st.button("🌾 Manage Crops", use_container_width=True):
            st.switch_page("pages/admin_crops.py")

    with nav_col2:
        if st.button("👥 Manage Users", use_container_width=True):
            st.switch_page("pages/admin_users.py")

    with nav_col3:
        if st.button("📊 Manage Predictions", use_container_width=True):
            st.switch_page("pages/admin_predictions.py")

    with nav_col4:
        if st.button("🔄 Refresh Dashboard", use_container_width=True):
            st.rerun()

    st.markdown("---")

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

    # Statistics
    st.markdown(
        '<div class="section-heading">📈 System Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Users",
            dashboard.get("total_users", 0)
        )

    with col2:
        st.metric(
            "Total Admins",
            dashboard.get("total_admins", 0)
        )

    with col3:
        st.metric(
            "Total Crops",
            dashboard.get("total_crops", 0)
        )

    with col4:
        st.metric(
            "Total Predictions",
            dashboard.get("total_predictions", 0)
        )

    st.markdown("---")

    # Recent predictions
    st.markdown(
        '<div class="section-heading">📊 Recent Predictions</div>',
        unsafe_allow_html=True
    )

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
        
        # Replace empty confidence values
        if "Confidence" in df.columns:
            df["Confidence"] = df["Confidence"].replace(
                ["None", "null", ""], pd.NA)
            
            # Hide Confidence if no records have a value
            if df["Confidence"].isna().all():
                df = df.drop(columns=["Confidence"])
        
        # Arrange columns in a logical order
        display_columns = [
            "Prediction ID",
            "User Name",
            "User Email",
            "Recommended Crop",
            "Date",
            "Confidence"
        ]
        df = df[[col for col in display_columns if col in df.columns]]
        
        st.dataframe(
            df,use_container_width=True,hide_index=True)
    else:
        st.info("No predictions available yet.")


    st.markdown("---")

    # Admin logout
    logout_col1, logout_col2 = st.columns([5, 1])

    with logout_col1:
        st.caption(
            "Weather-Based Crop Recommendation System | "
            "Administrator Panel"
        )

    with logout_col2:
        if st.button(
            "🚪 Admin Logout",
            type="primary",
            use_container_width=True
        ):

            logout_response = api_session.post(
                LOGOUT_URL,
                timeout=10
            )

            if logout_response.ok:

                st.session_state.logged_in = False
                st.session_state.user = None
                st.session_state.admin = None
                st.session_state.admin_logged_in = False

                api_session.close()
                st.session_state.api_session = requests.Session()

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
