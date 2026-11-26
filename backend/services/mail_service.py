
import os
import smtplib
import ssl
from email.message import EmailMessage


def send_otp_email(receiver_email, otp, purpose="registration"):
    """Send OTP using Gmail SMTP."""

    smtp_server = os.getenv("MAIL_SERVER")
    smtp_port = int(os.getenv("MAIL_PORT", "587"))
    username = os.getenv("MAIL_USERNAME")
    password = os.getenv("MAIL_PASSWORD")
    sender = os.getenv("MAIL_DEFAULT_SENDER", username)

    if not all([smtp_server, username, password, sender]):
        raise ValueError("Email configuration is incomplete.")

    message = EmailMessage()
    message["Subject"] = "Crop Recommendation System - Email Verification"
    message["From"] = sender
    message["To"] = receiver_email

    message.set_content(f"""
Hello,

Your OTP for {purpose} is: {otp}

This OTP is valid for 5 minutes.

Please do not share this OTP with anyone.

Weather-Based Crop Recommendation System
""")

    context = ssl.create_default_context()

    with smtplib.SMTP(smtp_server, smtp_port, timeout=20) as server:
        server.starttls(context=context)
        server.login(username, password)
        server.send_message(message)

    return True
