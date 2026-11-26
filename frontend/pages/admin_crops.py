
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Admin Crop Management",
    page_icon="🌾",
    layout="wide"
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

st.title("🌾 Crop Management")
st.write("Manage crop information in the system.")
st.divider()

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
