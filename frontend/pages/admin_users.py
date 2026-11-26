
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin User Management",
    page_icon="Users",
    layout="wide"
)

API_BASE_URL = "http://127.0.0.1:5000/api"

VERIFY_URL = f"{API_BASE_URL}/admin/verify"
USERS_URL = f"{API_BASE_URL}/admin/users"

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session


# ==========================================
# PAGE HEADER
# ==========================================

st.title("Admin User Management")
st.write("View all registered users in the system.")
st.divider()


# ==========================================
# ADMIN AUTHENTICATION
# ==========================================

try:
    verify_response = api_session.get(
        VERIFY_URL,
        timeout=10
    )

    if not verify_response.ok:
        st.error("Admin authentication required.")

        if st.button("Go to Login"):
            st.switch_page("pages/login.py")

        st.stop()

    admin_data = verify_response.json().get("admin", {})

    st.subheader(
        f"Welcome, {admin_data.get('name', 'Admin')}"
    )

    # ======================================
    # FETCH REGISTERED USERS
    # ======================================

    response = api_session.get(
        USERS_URL,
        timeout=10
    )

    result = response.json()

    if not response.ok or not result.get("success"):
        st.error(
            result.get(
                "message",
                "Unable to load registered users."
            )
        )
        st.stop()

    users = result.get("users", [])

    # ======================================
    # USER STATISTICS
    # ======================================

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Registered Users",
            result.get("total_users", len(users))
        )

    with col2:
        st.metric(
            "User Records Loaded",
            len(users)
        )

    st.divider()

    # ======================================
    # VIEW REGISTERED USERS
    # ======================================

    st.subheader("All Registered Users")

    if users:

        user_df = pd.DataFrame(users)

        display_columns = [
            "id",
            "name",
            "email",
            "created_at"
        ]

        user_df = user_df[display_columns]

        user_df.columns = [
            "User ID",
            "Name",
            "Email",
            "Registration Date"
        ]

        st.dataframe(
            user_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No registered users found.")

    st.divider()

    # ======================================
    # ACTIONS
    # ======================================

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Refresh Users",
            use_container_width=True
        ):
            st.rerun()

    with col2:
        if st.button(
            "Back to Admin Dashboard",
            use_container_width=True
        ):
            st.switch_page(
                "pages/admin_dashboard.py"
            )

except requests.exceptions.RequestException:
    st.error(
        "Unable to connect to Flask backend. "
        "Please make sure the backend is running."
    )

except ValueError:
    st.error("Invalid response received from backend.")

except Exception as error:
    st.error(f"Unexpected error: {error}")
