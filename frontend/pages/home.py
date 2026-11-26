
import streamlit as st

st.set_page_config(
    page_title="Weather Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None


# Header
st.title("🌱 Weather-Based Crop Recommendation System")

st.write(
    "Make smarter farming decisions using Machine Learning "
    "and weather-based soil information."
)

st.divider()


# Main section
col1, col2 = st.columns([1.5, 1])

with col1:
    st.header("Find the Right Crop for Your Land")

    st.write(
        """
        Our system uses Machine Learning to recommend suitable crops
        based on the following agricultural parameters:

        - Nitrogen (N)
        - Phosphorus (P)
        - Potassium (K)
        - Temperature
        - Humidity
        - Soil pH
        - Rainfall
        """
    )

    if st.button("🌾 Predict Crop", type="primary"):
        if st.session_state.logged_in:
            st.switch_page("pages/prediction.py")
        else:
            st.info("Please log in to access crop prediction.")
            st.switch_page("pages/login.py")

with col2:
    st.subheader("How It Works")

    st.markdown(
        """
        **1. Create an Account**

        Register using your email and verify it with OTP.

        **2. Enter Soil Details**

        Provide soil nutrients and weather information.

        **3. Get Crop Recommendation**

        Receive a machine-learning-based crop prediction.
        """
    )


st.divider()

# Footer
st.caption(
    "Weather-Based Crop Recommendation System | BCA Academic Project"
)
