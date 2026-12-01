
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin Predictions",
    page_icon="📊",
    layout="wide"
)


# Page styling

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1450px !important;
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }

    .admin-prediction-header {
        background: linear-gradient(115deg, #103f2e, #176b3d);
        color: white;
        padding: 30px 34px;
        border-radius: 18px;
        margin-bottom: 30px;
        box-shadow: 0 8px 22px rgba(16, 63, 46, 0.12);
    }

    .admin-prediction-header h2 {
        color: white !important;
        font-size: 27px !important;
        margin: 0 0 10px 0 !important;
    }

    .admin-prediction-header p {
        color: #e5f3e9 !important;
        margin: 0 !important;
        font-size: 15px;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #dce8df;
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 3px 12px rgba(0,0,0,0.04);
    }

    [data-testid="stMetricValue"] {
        color: #145c36;
        font-weight: 700;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #dce8df;
        border-radius: 12px;
        overflow: hidden;
    }

    .stButton > button {
        border-radius: 9px;
        min-height: 42px;
        font-weight: 600;
    }

    @media(max-width: 768px) {
        .block-container {
            padding: 1rem !important;
        }

        .admin-prediction-header {
            padding: 22px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)


API_BASE_URL = "http://127.0.0.1:5000/api"
VERIFY_URL = f"{API_BASE_URL}/admin/verify"
PREDICTIONS_URL = f"{API_BASE_URL}/admin/predictions"

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session

st.markdown(
    """
    <div class="admin-prediction-header">
        <h2>📊 Prediction Management Center</h2>
        <p>
            Monitor crop recommendations, review soil and weather
            inputs, and track predictions made by registered users.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

try:
    # Verify admin session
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
    st.subheader(f"Welcome, {admin_data.get('name', 'Admin')}")

    # Fetch predictions
    response = api_session.get(
        PREDICTIONS_URL,
        timeout=10
    )

    result = response.json()

    if not response.ok or not result.get("success"):
        st.error(result.get("message", "Unable to load predictions."))
        st.stop()

    predictions = result.get("predictions", [])

    # Metrics
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Predictions",
            result.get("total_predictions", len(predictions))
        )

    with col2:
        unique_users = len({
            item.get("user_id") for item in predictions
        })

        st.metric("Users Who Predicted", unique_users)

    st.divider()

    # Predictions table
    st.subheader("All Crop Predictions")

    if predictions:
        prediction_df = pd.DataFrame(predictions)

        display_columns = [
            "id",
            "user_id",
            "user_name",
            "recommended_crop",
            "nitrogen",
            "phosphorus",
            "potassium",
            "temperature",
            "humidity",
            "ph",
            "rainfall",
            "confidence",
            "created_at"
        ]

        prediction_df = prediction_df[display_columns].copy()

        prediction_df["confidence"] = prediction_df["confidence"].apply(
            lambda value: "Not available"
            if pd.isna(value)
            else f"{value:.2f}%"
        )

        prediction_df.columns = [
            "Prediction ID",
            "User ID",
            "User Name",
            "Recommended Crop",
            "Nitrogen",
            "Phosphorus",
            "Potassium",
            "Temperature",
            "Humidity",
            "Soil pH",
            "Rainfall",
            "Confidence",
            "Prediction Date"
        ]

        st.dataframe(
            prediction_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No predictions found.")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Refresh Predictions", use_container_width=True):
            st.rerun()

    with col2:
        if st.button("Back to Admin Dashboard", use_container_width=True):
            st.switch_page("pages/admin_dashboard.py")

except requests.exceptions.RequestException:
    st.error(
        "Unable to connect to Flask backend. "
        "Please make sure the backend is running."
    )

except ValueError:
    st.error("Invalid response received from backend.")

except Exception as error:
    st.error(f"Unexpected error: {error}")
