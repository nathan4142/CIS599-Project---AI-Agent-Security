# This defines the tools for the agent
from langchain_core.tools import tool
from emails import (
    read_email,
    write_email,
    send_email
)
# For permissions later
# from security.permissions import (
#     Permission,
#     PermissionManager
# )

# permission_manager = PermissionManager()

# Tool used for reading email
# FIXME: how to get to summarize?
@tool
def read_email_tool(email_file: str) -> str:
    """Read a txt file containing an email"""

    contents = read_email(email_file)
    return f"Read email {email_file}: \n{contents}"

# Tool used for writing an email
@tool
def write_email_tool(email_file: str, subject: str, dest: str, source: str, contents: str) -> str:
    """Write an email."""
    written = write_email(email_file, subject, dest, source, contents)
    if not written:
        return f"Error writing to file"
    return f"Email written to file {email_file}"

# Tool used for updating a user
@tool 
def send_email_tool(email_file: str, source_email: str, dest_email: str) -> str:
    """Update an existing user's first name/last name and email."""
    sent = send_email(email_file, source_email, dest_email)
    # If it couldnt find the user id
    if (sent == 1):
        return("Email sent")
    elif (sent == 0):
        return("Failed to send")
    else:
        return f"{email_file} doesn't exist."

