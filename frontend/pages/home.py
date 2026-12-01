
import streamlit as st
from pathlib import Path

# Page configuration

st.set_page_config(
    page_title="Home | Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)

# Load custom CSS

CSS_FILE = Path(__file__).parent.parent / "assets" / "style.css"

if CSS_FILE.exists():
    with open(CSS_FILE, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

# Custom styling

st.markdown(
    """
    <style>
        section[data-testid="stSidebar"],
        button[data-testid="stSidebarCollapsedControl"],
        [data-testid="stSidebarNav"] {
            display: none !important;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .hero-section {
            background: linear-gradient(120deg, #123b2a, #166534);
            padding: 55px 35px;
            border-radius: 20px;
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }

        .hero-section h1 {
            color: white !important;
            font-size: 38px;
        }

        .hero-section p {
            color: #e2f5e8 !important;
            font-size: 17px;
        }

        .feature-card {
            background: white;
            padding: 23px;
            border-radius: 15px;
            border: 1px solid #dce8dc;
            min-height: 175px;
            box-shadow: 0 4px 14px rgba(20,83,45,0.05);
        }

        .feature-card h3 {
            color: #14532d !important;
            font-size: 19px;
        }

        .feature-card p {
            color: #64748b !important;
            font-size: 14px;
        }

        .step-card {
            background: #f0f7f1;
            padding: 20px;
            border-radius: 13px;
            border-left: 4px solid #166534;
            min-height: 145px;
        }

        .step-card h3 {
            color: #14532d !important;
            font-size: 18px;
        }

        .step-card p {
            color: #475569 !important;
        }
    /* HOME PAGE - FULL WIDTH LAYOUT */
    .block-container {
    max-width: 1250px !important;
    width: 92% !important;
    padding-top: 1.5rem !important;
    padding-bottom: 1rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
    }

/* Compact hero section */
.hero-section {
    padding: 38px 30px !important;
    margin-bottom: 22px !important;
}

.hero-section h1 {
    font-size: 36px !important;
    line-height: 1.25 !important;
}

/* Feature cards */
.feature-card {
    min-height: 155px !important;
}

/* Process cards */
.step-card {
    min-height: 125px !important;
}

    </style>
    """,
    unsafe_allow_html=True
)

# Session state

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

# Hero section

st.markdown(
    """
    <div class="hero-section">
        <div style="font-size:60px;">🌱</div>
        <h1>Weather-Based Crop Recommendation System</h1>
        <p>
            Smart Farming Decisions Through Machine Learning
        </p>
        <p>
            Analyse soil and weather parameters to discover
            suitable crops for your agricultural land.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# Action buttons

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    if st.button("🌾 Get Crop Recommendation", use_container_width=True):
        if st.session_state.logged_in:
            st.switch_page("pages/prediction.py")
        else:
            st.info("Please log in to access crop prediction.")
            st.switch_page("pages/login.py")

with col2:
    if st.button("🔐 Login", use_container_width=True):
        st.switch_page("pages/login.py")

with col3:
    if st.button("📝 Create Account", use_container_width=True):
        st.switch_page("pages/register.py")

st.divider()

# Project introduction

st.markdown(
    "<h2 style='text-align:center;'>About Our System</h2>",
    unsafe_allow_html=True
)

st.markdown(
    """
    <p style="text-align:center;color:#64748b;">
        Our project uses a trained Machine Learning model to
        recommend suitable crops based on agricultural inputs.
    </p>
    """,
    unsafe_allow_html=True
)

st.write("")

# Feature cards

f1, f2, f3 = st.columns(3)

with f1:
    st.markdown(
        """
        <div class="feature-card">
            <div style="font-size:35px;">🌱</div>
            <h3>Soil Analysis</h3>
            <p>
                Analyse Nitrogen, Phosphorus, Potassium
                and soil pH values.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f2:
    st.markdown(
        """
        <div class="feature-card">
            <div style="font-size:35px;">🌦️</div>
            <h3>Weather Parameters</h3>
            <p>
                Consider temperature, humidity
                and rainfall measurements.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f3:
    st.markdown(
        """
        <div class="feature-card">
            <div style="font-size:35px;">🤖</div>
            <h3>Machine Learning</h3>
            <p>
                Generate crop recommendations
                using a trained Random Forest model.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.write("")
st.divider()

# How it works

st.markdown(
    "<h2 style='text-align:center;'>How It Works</h2>",
    unsafe_allow_html=True
)

s1, s2, s3 = st.columns(3)

with s1:
    st.markdown(
        """
        <div class="step-card">
            <h3>01. Enter Parameters</h3>
            <p>
                Provide soil nutrient and weather information.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with s2:
    st.markdown(
        """
        <div class="step-card">
            <h3>02. Analyse Data</h3>
            <p>
                The trained machine learning model processes
                the seven input parameters.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with s3:
    st.markdown(
        """
        <div class="step-card">
            <h3>03. Get Recommendation</h3>
            <p>
                View the crop predicted by the model.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.write("")
st.divider()

# Footer

st.markdown(
    """
    <div style="
        text-align:center;
        padding:20px;
        color:#64748b;
        font-size:13px;
    ">
        <strong style="color:#14532d;">
            Weather-Based Crop Recommendation System
        </strong>
        <br>
        BCA Academic Project
        <br><br>
        Educational decision-support system.
        Recommendations are not a guarantee of crop yield or profit.
    </div>
    """,
    unsafe_allow_html=True
)
