
import streamlit as st
import requests
import pandas as pd


def show_dashboard():

    # Dashboard-specific styling
    st.markdown(
        """
        <style>
        .dashboard-hero {
            background: linear-gradient(120deg, #14532d, #166534);
            padding: 28px 32px;
            border-radius: 16px;
            color: white;
            margin: 10px 0 25px 0;
            box-shadow: 0 5px 18px rgba(20, 83, 45, 0.13);
        }

        .dashboard-hero h2 {
            color: white !important;
            font-size: 27px !important;
            margin: 0 0 8px 0 !important;
        }

        .dashboard-hero p {
            color: #e2f5e9 !important;
            font-size: 15px;
            margin: 0;
        }

        .section-heading {
            color: #14532d;
            font-size: 21px;
            font-weight: 700;
            margin: 15px 0 12px 0;
        }

        [data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #dce9df;
            border-radius: 13px;
            padding: 18px 20px;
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

        </style>
        """,
        unsafe_allow_html=True
    )

    # Authentication check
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

        # Dashboard data
        total = result.get("total_predictions", 0)
        popular_crop = result.get("popular_crop") or "N/A"
        recent = result.get("recent_predictions", [])
        crop_stats = result.get("crop_statistics", [])

        # Welcome section
        st.markdown(
            """
            <div class="dashboard-hero">
                <h2>🌱 Welcome to Your Dashboard</h2>
                <p>
                    Track your crop recommendations, explore statistics,
                    and review your recent prediction activities.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Prediction overview
        st.markdown(
            '<div class="section-heading">📊 Prediction Overview</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="Total Predictions",
                value=total,
                help="Total number of saved crop predictions."
            )

        with col2:
            st.metric(
                label="Most Recommended Crop",
                value=str(popular_crop).title()
            )

        with col3:
            st.metric(
                label="Different Crops",
                value=len(crop_stats)
            )

        st.markdown("---")

        # Crop statistics
        st.markdown(
            '<div class="section-heading">🌾 Crop Recommendation Statistics</div>',
            unsafe_allow_html=True
        )

        if crop_stats:
            chart_data = pd.DataFrame(crop_stats)

            if {"recommended_crop", "total"}.issubset(chart_data.columns):
                chart_data = chart_data.set_index("recommended_crop")

                st.bar_chart(
                    chart_data["total"],
                    y_label="Number of Predictions",
                    x_label="Recommended Crop"
                )
            else:
                st.info("Crop statistics data is not in the expected format.")
        else:
            st.info("No crop statistics available yet. Make your first prediction!")

        st.markdown("---")

        # Recent predictions
        st.markdown(
            '<div class="section-heading">🕒 Recent Predictions</div>',
            unsafe_allow_html=True
        )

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
            "🌱 Statistics are based on your saved prediction records."
        )

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to Flask. Please start the backend.")

    except requests.exceptions.Timeout:
        st.error("Dashboard request timed out.")

    except ValueError:
        st.error("Invalid JSON response received from the backend.")

    except Exception as error:
        st.error(f"Dashboard loading failed: {error}")
