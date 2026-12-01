
import streamlit as st
import pandas as pd
import requests
import html

st.set_page_config(
    page_title="Admin User Management",
    page_icon="👥",
    layout="wide"
)

# Page styling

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
            padding: 28px 32px;
            border-radius: 16px;
            color: white;
            margin-bottom: 25px;
            box-shadow: 0 5px 18px rgba(16,63,43,0.12);
        }

        .admin-hero h2 {
            color: white !important;
            font-size: 27px !important;
            margin: 0 0 8px 0 !important;
            border: none !important;
        }

        .admin-hero p {
            color: #e2f5e9 !important;
            margin: 0;
            font-size: 15px;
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
            min-height: 110px;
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

        [data-testid="stDataFrame"] {
            border: 1px solid #dce9df;
            border-radius: 12px;
            overflow: hidden;
        }

        .stButton > button {
            min-height: 44px;
            border-radius: 9px;
            font-weight: 600;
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
    </style>
    """,
    unsafe_allow_html=True
)

# API configuration

API_BASE_URL = "http://127.0.0.1:5000/api"

VERIFY_URL = f"{API_BASE_URL}/admin/verify"
USERS_URL = f"{API_BASE_URL}/admin/users"

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session

# Admin authentication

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
    admin_name = html.escape(
        str(admin_data.get("name", "Admin"))
    )

    # Welcome header

    st.markdown(
        f"""
        <div class="admin-hero">
            <h2>👥 User Management</h2>
            <p>
                Welcome, {admin_name}. View and monitor
                all registered users in your system.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Fetch users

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

    # User statistics

    st.markdown(
        '<div class="section-heading">📊 User Overview</div>',
        unsafe_allow_html=True
    )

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

    st.markdown("---")

    # Registered users

    st.markdown(
        '<div class="section-heading">📋 All Registered Users</div>',
        unsafe_allow_html=True
    )

    if users:

        user_df = pd.DataFrame(users)

        display_columns = [
            "id",
            "name",
            "email",
            "created_at"
        ]

        user_df = user_df.reindex(
            columns=display_columns
        )

        user_df.columns = [
            "User ID",
            "Name",
            "Email",
            "Registration Date"
        ]

        # Search users

        search_query = st.text_input(
            "🔍 Search Users",
            placeholder="Search by name or email..."
        )

        if search_query.strip():
            search_query = search_query.strip()

            mask = (
                user_df["Name"].astype(str).str.contains(
                    search_query,
                    case=False,
                    na=False
                )
                |
                user_df["Email"].astype(str).str.contains(
                    search_query,
                    case=False,
                    na=False
                )
            )

            filtered_df = user_df[mask]

        else:
            filtered_df = user_df

        st.caption(
            f"Showing {len(filtered_df)} of {len(user_df)} users"
        )

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        if filtered_df.empty:
            st.info("No users match your search.")

    else:
        st.info("No registered users found.")

    # Page actions

    st.markdown("---")

    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button(
            "🔄 Refresh Users",
            use_container_width=True
        ):
            st.rerun()

    with col2:
        if st.button(
            "← Back to Admin Dashboard",
            use_container_width=True
        ):
            st.switch_page(
                "pages/admin_dashboard.py"
            )

    st.markdown("---")

    st.caption(
        "Weather-Based Crop Recommendation System | "
        "Administrator Panel"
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
