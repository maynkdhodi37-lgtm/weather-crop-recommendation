
from backend.models.dashboard_model import (
    get_user_dashboard_stats,
    get_admin_dashboard_stats
)


def get_user_dashboard(user_id):
    """Get dashboard statistics for a user."""
    return get_user_dashboard_stats(user_id)


def get_admin_dashboard():
    """Get dashboard statistics for the admin."""
    return get_admin_dashboard_stats()
