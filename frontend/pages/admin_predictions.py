
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin Predictions",
    page_icon="📊",
    layout="wide"
)

API_BASE_URL = "http://127.0.0.1:5000/api"
VERIFY_URL = f"{API_BASE_URL}/admin/verify"
PREDICTIONS_URL = f"{API_BASE_URL}/admin/predictions"

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session

st.title("Prediction Management")
st.write("View all crop predictions made by registered users.")
st.divider()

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
