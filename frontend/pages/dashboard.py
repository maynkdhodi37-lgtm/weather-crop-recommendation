import streamlit as st
import requests
import pandas as pd


def show_dashboard():

    st.title("🌱 User Dashboard")
    st.write("Welcome to your Weather-Based Crop Recommendation System.")

    # Check authentication
    if not st.session_state.get("logged_in"):
        st.warning("Please log in to view your dashboard.")
        return

    api_session = st.session_state.get("api_session")

    if api_session is None:
        st.error("API session not found. Please log in again.")
        return

    try:
        response = api_session.get(
            "http://127.0.0.1:5000/api/dashboard",
            timeout=10
        )

        result = response.json()

        if response.status_code == 401:
            st.error("Your login session has expired. Please log in again.")
            return

        if not response.ok or not result.get("success"):
            st.error(result.get("message", "Unable to load dashboard."))
            return

        # Dashboard statistics
        total = result.get("total_predictions", 0)
        popular_crop = result.get("popular_crop") or "N/A"
        recent = result.get("recent_predictions", [])
        crop_stats = result.get("crop_statistics", [])

        st.markdown("---")
        st.subheader("📊 Prediction Overview")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Predictions", total)

        with col2:
            st.metric("Most Recommended Crop", popular_crop.title())

        with col3:
            st.metric("Different Crops", len(crop_stats))

        st.markdown("---")

        # Crop statistics chart
        st.subheader("🌾 Crop Recommendation Statistics")

        if crop_stats:
            chart_data = pd.DataFrame(crop_stats)
            chart_data = chart_data.set_index("recommended_crop")

            st.bar_chart(
                chart_data["total"],
                y_label="Number of Predictions",
                x_label="Recommended Crop"
            )
        else:
            st.info("No crop statistics available yet.")

        st.markdown("---")

        # Recent predictions
        st.subheader("🕒 Recent Predictions")

        if recent:
            recent_data = pd.DataFrame(recent)

            recent_data = recent_data.rename(columns={
                "id": "Prediction ID",
                "recommended_crop": "Recommended Crop",
                "created_at": "Prediction Date"
            })

            st.dataframe(
                recent_data,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No predictions available yet.")

        st.markdown("---")
        st.caption(
            "Statistics are based on your saved prediction records."
        )

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to Flask. Please start the backend.")

    except requests.exceptions.Timeout:
        st.error("Dashboard request timed out.")

    except Exception as error:
        st.error(f"Dashboard loading failed: {error}")
