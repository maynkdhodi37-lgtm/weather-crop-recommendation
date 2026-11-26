
from backend.models.admin_model import (
    get_admin_by_email,
    get_admin_by_id,
    create_admin,
    admin_exists
)

from backend.models.user_model import get_all_users


# ==========================================
# ADMIN SERVICE
# ==========================================

def get_all_registered_users():
    """Return all registered users for admin management."""

    return get_all_users()


__all__ = [
    "get_admin_by_email",
    "get_admin_by_id",
    "create_admin",
    "admin_exists",
    "get_all_registered_users"
]
