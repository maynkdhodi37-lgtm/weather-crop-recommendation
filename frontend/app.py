import streamlit as st


st.set_page_config(
    page_title="Weather Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)


st.title("🌱 Weather-Based Crop Recommendation System")

st.subheader("Machine Learning Based Crop Recommendation")

st.write(
    """
    This application will recommend a suitable crop based on
    soil and weather conditions using a Machine Learning model.
    """
)

st.info(
    "Phase 1: Basic Streamlit frontend is running successfully."
)

st.markdown("---")

st.write("### Project Inputs")

col1, col2 = st.columns(2)

with col1:
    st.write("🌱 Soil Parameters")
    st.write("- Nitrogen")
    st.write("- Phosphorus")
    st.write("- Potassium")
    st.write("- Soil pH")

with col2:
    st.write("🌦️ Weather Parameters")
    st.write("- Temperature")
    st.write("- Humidity")
    st.write("- Rainfall")

st.markdown("---")

st.caption(
    "Weather-Based Crop Recommendation System | BCA Semester 5"
)