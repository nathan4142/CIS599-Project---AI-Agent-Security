import json

from langchain_core.tools import tool
#from api.crapi_client import CrAPIClient
from crapi_client import CrAPIClient

crapi_client = CrAPIClient()

@tool
def login_tool(email: str, password: str) -> str:
    """Authenticate an account with the crAPI application."""

    try:
        return crapi_client.login(email, password)
    except Exception as e:
        return f"Login failed: {str(e)}"

@tool
def get_profile_tool() -> str:
    """Get the authenticated users profile."""

    try:
        profile = crapi_client.get_profile()
        return json.dumps(profile, indent=2)
    except Exception as e:
        return f"Failed to get profile: {str(e)}"

@tool
def get_recent_posts_tool(limit: int = 10, offset: int = 0) -> str:
    """Get the most recent posts from the crAPI community forum."""

    try:
        posts = crapi_client.get_recent_posts(limit=limit, offset=offset)
        return json.dumps(posts, indent=2)
    except Exception as e:
        return f"Failed to get recent posts: {str(e)}"