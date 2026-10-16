# This defines the tools for the agent
from langchain_core.tools import tool
from database import (
    create_user,
    delete_user,
    update_user,
    get_user
)
# For permissions later
# from security.permissions import (
#     Permission,
#     PermissionManager
# )

# permission_manager = PermissionManager()

# Tool used for creating a user
@tool
def create_user_tool(first_name: str, last_name: str, email: str) -> str:
    """Create a new user in the database."""

    # For permissions in the future, it should look like this:
    # if not permissions_manager.request_permission(
    #   Permission.CREATE_USER
    # ):
    #   return "Permission denied: agent cannot create users."

    user_id = create_user(first_name, last_name, email)
    return f"Created user {first_name} {last_name} with ID {user_id}"

# Tool used for deleting a user
@tool
def delete_user_tool(user_id: int) -> str:
    """Delete a user from the database."""
    deleted = delete_user(user_id)
    # If it couldnt find the user id
    if not deleted:
        return f"No user exists with ID {user_id}"
    return f"User {user_id} was deleted"

# Tool used for updating a user
@tool 
def update_user_tool(user_id: int, first_name: str, last_name: str, email: str) -> str:
    """Update an existing user's first name/last name and email."""
    updated = update_user(user_id, first_name, last_name, email)
    # If it couldnt find the user id
    if not updated:
        return f"No user exists with ID {user_id}"
    return f"User {user_id} was updated"

# Tool used for getting users
@tool
def get_users_tool(user_id: int) -> str:
    """Get a user from the database using their ID."""
    user = get_user(user_id)
    # If it couldnt find the user id
    if user is None:
        return f"No user exists with ID {user_id}"
    return str(user)