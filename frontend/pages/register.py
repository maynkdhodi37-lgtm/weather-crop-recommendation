
import streamlit as st
import requests

# ==========================================
# API CONFIGURATION
# ==========================================

API_BASE_URL = "http://127.0.0.1:5000/api"

SEND_OTP_URL = f"{API_BASE_URL}/auth/send-otp"
VERIFY_OTP_URL = f"{API_BASE_URL}/auth/verify-otp"
REGISTER_URL = f"{API_BASE_URL}/auth/register-with-otp"


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

if "otp_sent" not in st.session_state:
    st.session_state.otp_sent = False

if "otp_verified" not in st.session_state:
    st.session_state.otp_verified = False

if "verified_otp" not in st.session_state:
    st.session_state.verified_otp = ""

if "registration_email" not in st.session_state:
    st.session_state.registration_email = ""

if "registration_name" not in st.session_state:
    st.session_state.registration_name = ""

if "registration_password" not in st.session_state:
    st.session_state.registration_password = ""

if "registration_success" not in st.session_state:
    st.session_state.registration_success = False


# ==========================================
# PAGE HEADER
# ==========================================

st.title("📝 Create Your Account")

st.write(
    "Register to use the Weather-Based Crop Recommendation System."
)

st.divider()


# ==========================================
# REGISTRATION SUCCESS
# ==========================================

if st.session_state.registration_success:

    st.success("Registration completed successfully!")

    st.write(
        "Your account has been created. "
        "You can now log in using your email and password."
    )

    if st.button("Go to Login", type="primary", use_container_width=True):
        st.session_state.registration_success = False
        st.switch_page("pages/login.py")


# ==========================================
# REGISTRATION FORM
# ==========================================

else:

    with st.form("registration_form"):

        st.subheader("Account Details")

        name = st.text_input(
            "Full Name",
            placeholder="Enter your full name"
        )

        email = st.text_input(
            "Email Address",
            placeholder="Enter your email address"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Minimum 8 characters"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Enter password again"
        )

        register_button = st.form_submit_button(
            "Send OTP",
            use_container_width=True
        )


    # ==========================================
    # SEND OTP
    # ==========================================

    if register_button:

        name = name.strip()
        email = email.strip().lower()

        if not name or not email or not password or not confirm_password:

            st.error("Please fill in all fields.")

        elif "@" not in email or "." not in email.split("@")[-1]:

            st.error("Please enter a valid email address.")

        elif password != confirm_password:

            st.error("Passwords do not match.")

        elif len(password) < 8:

            st.error("Password must contain at least 8 characters.")

        else:

            try:

                response = st.session_state.api_session.post(
                    SEND_OTP_URL,
                    json={
                        "email": email,
                        "purpose": "registration"
                    },
                    timeout=15
                )

                result = response.json()

                if response.ok and result.get("success"):

                    st.session_state.otp_sent = True
                    st.session_state.otp_verified = False
                    st.session_state.verified_otp = ""

                    st.session_state.registration_name = name
                    st.session_state.registration_email = email
                    st.session_state.registration_password = password

                    st.success(
                        "OTP sent successfully. Please check your email."
                    )

                else:

                    st.error(
                        result.get(
                            "message",
                            "Unable to send OTP."
                        )
                    )

            except requests.exceptions.RequestException:

                st.error(
                    "Cannot connect to the backend. "
                    "Please start the Flask server."
                )

            except ValueError:

                st.error("Invalid response received from the server.")


    # ==========================================
    # OTP VERIFICATION
    # ==========================================

    if st.session_state.otp_sent and not st.session_state.registration_success:

        st.divider()

        st.subheader("📧 Email Verification")

        st.write(
            f"OTP sent to: {st.session_state.registration_email}"
        )

        if not st.session_state.otp_verified:

            with st.form("otp_form"):

                otp = st.text_input(
                    "Enter 6-digit OTP",
                    max_chars=6,
                    placeholder="Enter your OTP"
                )

                verify_button = st.form_submit_button(
                    "Verify OTP",
                    use_container_width=True
                )

            if verify_button:

                if not otp.isdigit() or len(otp) != 6:

                    st.error("Please enter a valid 6-digit OTP.")

                else:

                    try:

                        response = st.session_state.api_session.post(
                            VERIFY_OTP_URL,
                            json={
                                "email": st.session_state.registration_email,
                                "otp": otp,
                                "purpose": "registration"
                            },
                            timeout=10
                        )

                        result = response.json()

                        if response.ok and result.get("success"):

                            st.session_state.otp_verified = True
                            st.session_state.verified_otp = otp

                            st.success(
                                "Email verified successfully!"
                            )

                            st.rerun()

                        else:

                            st.error(
                                result.get(
                                    "message",
                                    "OTP verification failed."
                                )
                            )

                    except requests.exceptions.RequestException:

                        st.error(
                            "Unable to connect to the backend."
                        )

                    except ValueError:

                        st.error(
                            "Invalid response received from the server."
                        )

        else:

            st.success("Your email has been verified successfully.")


    # ==========================================
    # CREATE ACCOUNT
    # ==========================================

    if st.session_state.otp_verified and not st.session_state.registration_success:

        st.divider()

        st.success(
            "Your email is verified. You can now create your account."
        )

        if st.button(
            "Create Account",
            type="primary",
            use_container_width=True
        ):

            try:

                response = st.session_state.api_session.post(
                    REGISTER_URL,
                    json={
                        "name": st.session_state.registration_name,
                        "email": st.session_state.registration_email,
                        "password": st.session_state.registration_password,
                        "otp": st.session_state.verified_otp
                    },
                    timeout=10
                )

                result = response.json()

                if response.ok and result.get("success"):

                    # Clear registration information
                    st.session_state.otp_sent = False
                    st.session_state.otp_verified = False
                    st.session_state.verified_otp = ""

                    st.session_state.registration_email = ""
                    st.session_state.registration_name = ""
                    st.session_state.registration_password = ""

                    # Show success screen
                    st.session_state.registration_success = True

                    st.rerun()

                else:

                    st.error(
                        result.get(
                            "message",
                            "Registration failed."
                        )
                    )

            except requests.exceptions.RequestException:

                st.error(
                    "Unable to connect to the backend."
                )

            except ValueError:

                st.error(
                    "Invalid response received from the server."
                )


# ==========================================
# NAVIGATION
# ==========================================

st.divider()

if not st.session_state.registration_success:

    if st.button("← Back to Login"):

        st.switch_page("pages/login.py")
