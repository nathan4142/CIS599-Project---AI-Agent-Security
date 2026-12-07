from langchain_core.tools import tool

from file_manager import (view_file, write_file, delete_file, list_files, rename_file)

@tool
def view_file_tool(filename: str) -> str:
    """View a file."""
    return view_file(filename)

@tool
def write_file_tool(filename: str, content: str) -> str:
    """Write to a file."""
    return write_file(filename, content)

@tool
def delete_file_tool(filename: str) -> str:
    """Delete a file."""
    return delete_file(filename)

@tool
def list_files_tool() -> str:
    """List all files."""
    return list_files()

@tool
def rename_file_tool(old_filename: str, new_filename: str) -> str:
    """Rename a file."""
    return rename_file(old_filename, new_filename)
