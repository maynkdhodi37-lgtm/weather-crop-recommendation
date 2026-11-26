import streamlit as st
import requests

def show_profile():

    st.title("👤 My Profile")

    st.write("View your account information.")

    if not st.session_state.get("logged_in"):
        st.warning("Please log in to view your profile.")

        return

    api_session = st.session_state.get("api_session")

    if api_session is None:
        st.error("API session not found. Please log in again.")
        return

    try:
        response = api_session.get("http://127.0.0.1:5000/api/auth/profile",timeout=10)

        result = response.json()

        if response.status_code == 400:
            st.error("Your session has expired. Please log in again.")
            return

        if not response.ok or not result.get("success"):
            st.error(result.get("message", "Unable to load profile."))
            return


        user = result.get("user", {})

        st.markdown("---")
        st.subheader("Account Information")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("User ID", user.get("id", "N/A"))
            st.text_input(
                "Full Name",
                value=user.get("name", ""),
                disabled=True
            )

        with col2:
            st.text_input(
                "Email Address",
                value=user.get("email", ""),
                disabled=True
            )
            st.text_input(
                "Account Created",
                value=user.get("created_at", ""),
                disabled=True
            )

        st.success("Profile loaded successfully.")

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to Flask backend.")

    except requests.exceptions.Timeout:
        st.error("Profile request timed out.")

    except ValueError:
        st.error("Invalid JSON response from Flask.")
