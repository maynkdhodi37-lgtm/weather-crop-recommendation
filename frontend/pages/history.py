
import streamlit as st
import pandas as pd

BASE_API_URL = "http://127.0.0.1:5000/api"
HISTORY_URL = f"{BASE_API_URL}/history"

def show_history():

    st.title("📜 Prediction History")
    st.write("View your previous crop recommendations.")

    # Check login
    if not st.session_state.get("logged_in"):
        st.warning("Please log in to view your history.")
        return

    api_session = st.session_state.get("api_session")

    if api_session is None:
        st.error("API session not found. Please log in again.")
        return

    try:
        response = api_session.get(
            HISTORY_URL,
            timeout=10
        )

        result = response.json()

        if response.status_code == 401:
            st.error("Your login session has expired. Please log in again.")
            return

        if not response.ok:
            st.error(result.get("message", "Unable to load history."))
            return

        history = result.get("history", [])

        if not history:
            st.info("No prediction history found.")
            return

        # Summary
        st.metric("Total Predictions", result.get("count", len(history)))

        # Prepare table
        df = pd.DataFrame(history)

        display_columns = [
            "id",
            "recommended_crop",
            "nitrogen",
            "phosphorus",
            "potassium",
            "temperature",
            "humidity",
            "ph",
            "rainfall",
            "created_at"
        ]

        df = df[[column for column in display_columns if column in df.columns]]

        df = df.rename(columns={
            "id": "Prediction ID",
            "recommended_crop": "Recommended Crop",
            "nitrogen": "Nitrogen",
            "phosphorus": "Phosphorus",
            "potassium": "Potassium",
            "temperature": "Temperature",
            "humidity": "Humidity",
            "ph": "Soil pH",
            "rainfall": "Rainfall",
            "created_at": "Prediction Date"
        })

        st.subheader("🌾 Your Previous Predictions")
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Detailed records
        st.subheader("Prediction Details")

        for record in history:
            crop = str(record.get("recommended_crop", "Unknown")).title()

            with st.expander(
                f"Prediction #{record.get('id')} — {crop}"
            ):
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Soil Parameters**")
                    st.write("Nitrogen:", record.get("nitrogen"))
                    st.write("Phosphorus:", record.get("phosphorus"))
                    st.write("Potassium:", record.get("potassium"))
                    st.write("Soil pH:", record.get("ph"))

                with col2:
                    st.write("**Weather Parameters**")
                    st.write("Temperature:", record.get("temperature"))
                    st.write("Humidity:", record.get("humidity"))
                    st.write("Rainfall:", record.get("rainfall"))

                st.caption(
                    f"Created at: {record.get('created_at')}"
                )

    except Exception as error:
        st.error(f"History loading failed: {error}")

show_history()