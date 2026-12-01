
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin Crop Management",
    page_icon="🌾",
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

    .admin-crop-header {
        background: linear-gradient(115deg, #103f2e, #176b3d);
        color: white;
        padding: 30px 34px;
        border-radius: 18px;
        margin-bottom: 30px;
        box-shadow: 0 8px 22px rgba(16, 63, 46, 0.12);
    }

    .admin-crop-header h2 {
        color: white !important;
        font-size: 27px !important;
        margin: 0 0 10px 0 !important;
    }

    .admin-crop-header p {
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

    [data-testid="stForm"] {
        background: #ffffff;
        border: 1px solid #dce8df;
        border-radius: 14px;
        padding: 22px;
        box-shadow: 0 3px 12px rgba(0,0,0,0.035);
    }

    .stButton > button,
    [data-testid="stFormSubmitButton"] button {
        border-radius: 9px;
        min-height: 42px;
        font-weight: 600;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #dce8df;
        border-radius: 12px;
        overflow: hidden;
    }

    @media(max-width: 768px) {
        .block-container {
            padding: 1rem !important;
        }

        .admin-crop-header {
            padding: 22px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)


API_BASE_URL = "http://127.0.0.1:5000/api"

VERIFY_URL = f"{API_BASE_URL}/admin/verify"
CROPS_URL = f"{API_BASE_URL}/crops/"

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

api_session = st.session_state.api_session


# -----------------------------------
# ADMIN AUTHENTICATION
# -----------------------------------
st.markdown(
    """
    <div class="admin-crop-header">
        <h2>🌾 Crop Management Center</h2>
        <p>
            Manage crop information, growing seasons,
            soil types and water requirements.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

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

    # -----------------------------------
    # FETCH CROPS
    # -----------------------------------

    response = api_session.get(
        CROPS_URL,
        timeout=10
    )

    result = response.json()

    if not response.ok or not result.get("success"):
        st.error(result.get("message", "Unable to load crops."))
        st.stop()

    crops = result.get("crops", [])

    st.metric("Total Crops", len(crops))

    # -----------------------------------
    # VIEW CROPS
    # -----------------------------------

    st.subheader("📋 All Crops")

    if crops:
        crop_df = pd.DataFrame(crops)
        st.dataframe(
            crop_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No crops found.")

    st.divider()

    # -----------------------------------
    # ADD CROP
    # -----------------------------------

    st.subheader("➕ Add New Crop")

    with st.form("add_crop_form"):

        crop_name = st.text_input("Crop Name")
        description = st.text_area("Description")
        season = st.text_input("Season")
        soil_type = st.text_input("Soil Type")
        water_requirement = st.text_input("Water Requirement")

        add_button = st.form_submit_button(
            "Add Crop",
            use_container_width=True
        )

    if add_button:
        if not crop_name.strip():
            st.error("Crop name is required.")

        else:
            payload = {
                "crop_name": crop_name.strip(),
                "description": description.strip(),
                "season": season.strip(),
                "soil_type": soil_type.strip(),
                "water_requirement": water_requirement.strip()
            }

            add_response = api_session.post(
                CROPS_URL,
                json=payload,
                timeout=10
            )

            add_result = add_response.json()

            if add_response.ok and add_result.get("success"):
                st.success(add_result.get("message"))
                st.rerun()
            else:
                st.error(
                    add_result.get("message", "Unable to add crop.")
                )

    st.divider()

    # -----------------------------------
    # EDIT CROP
    # -----------------------------------

    st.subheader("✏️ Edit Existing Crop")

    if crops:

        crop_options = {
            f"{crop['crop_name']} (ID: {crop['id']})": crop
            for crop in crops
        }

        selected_name = st.selectbox(
            "Select Crop",
            list(crop_options.keys())
        )

        selected_crop = crop_options[selected_name]

        with st.form("edit_crop_form"):

            edit_name = st.text_input(
                "Crop Name",
                value=selected_crop.get("crop_name", "")
            )

            edit_description = st.text_area(
                "Description",
                value=selected_crop.get("description") or ""
            )

            edit_season = st.text_input(
                "Season",
                value=selected_crop.get("season") or ""
            )

            edit_soil = st.text_input(
                "Soil Type",
                value=selected_crop.get("soil_type") or ""
            )

            edit_water = st.text_input(
                "Water Requirement",
                value=selected_crop.get("water_requirement") or ""
            )

            edit_button = st.form_submit_button(
                "Update Crop",
                use_container_width=True
            )

        if edit_button:

            if not edit_name.strip():
                st.error("Crop name is required.")

            else:
                payload = {
                    "crop_name": edit_name.strip(),
                    "description": edit_description.strip(),
                    "season": edit_season.strip(),
                    "soil_type": edit_soil.strip(),
                    "water_requirement": edit_water.strip()
                }

                edit_response = api_session.put(
                    f"{CROPS_URL}{selected_crop['id']}",
                    json=payload,
                    timeout=10
                )

                edit_result = edit_response.json()

                if edit_response.ok and edit_result.get("success"):
                    st.success(edit_result.get("message"))
                    st.rerun()
                else:
                    st.error(
                        edit_result.get(
                            "message",
                            "Unable to update crop."
                        )
                    )

    else:
        st.info("Add a crop before using the edit option.")

    st.divider()

    # -----------------------------------
    # DELETE CROP
    # -----------------------------------

    st.subheader("🗑️ Delete Crop")

    if crops:

        delete_options = {
            f"{crop['crop_name']} (ID: {crop['id']})": crop
            for crop in crops
        }

        delete_name = st.selectbox(
            "Select Crop to Delete",
            list(delete_options.keys()),
            key="delete_crop_selection"
        )

        selected_delete_crop = delete_options[delete_name]

        confirm_delete = st.checkbox(
            f"I confirm deletion of {selected_delete_crop['crop_name']}"
        )

        if st.button("Delete Selected Crop", type="primary"):

            if not confirm_delete:
                st.warning("Please confirm before deleting.")

            else:
                delete_response = api_session.delete(
                    f"{CROPS_URL}{selected_delete_crop['id']}",
                    timeout=10
                )

                delete_result = delete_response.json()

                if delete_response.ok and delete_result.get("success"):
                    st.success(delete_result.get("message"))
                    st.rerun()
                else:
                    st.error(
                        delete_result.get(
                            "message",
                            "Unable to delete crop."
                        )
                    )

    st.divider()

    if st.button("← Back to Admin Dashboard"):
        st.switch_page("pages/admin_dashboard.py")

except requests.exceptions.RequestException:
    st.error(
        "Unable to connect to Flask backend. "
        "Please start the backend server."
    )

except ValueError:
    st.error("Invalid response received from the backend.")
