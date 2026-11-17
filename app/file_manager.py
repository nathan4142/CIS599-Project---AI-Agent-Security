from pathlib import Path

FILE_DIRECTORY = Path(__file__).resolve().parent / "managed_files" # Set the directory to store managed files and permissions
FILE_DIRECTORY.mkdir(parents=True, exist_ok=True)

def get_file_path(filename: str) -> Path:
    if (
        not filename
        or filename in ["..", ".", "/", "\\", ":", "*", "?", "\"", "<", ">", "|"] # Check for invalid characters in the filename
        or Path(filename).name != filename
        or "\\" in filename
    ):
        raise ValueError("Invalid file name.")

    path = FILE_DIRECTORY / filename

    if path.is_symlink():
        raise ValueError("Invalid file path.")
    
    return path

# Reads file and returns its contents as a string. If the file does not exist, returns "File not found."
def read_file(filename: str) -> str:
    path = get_file_path(filename)

    if not path.is_file():
        return "File not found."

    return path.read_text(encoding="utf-8")

# Writes the given content to a file. If the file already exists, it will be overwritten. Returns a success message.
def write_file(filename: str, content: str) -> str:
    path = get_file_path(filename)

    path.write_text(content, encoding="utf-8")

    return f"File '{filename}' written successfully."

# Deletes the specified file. Returns a success message if the file is deleted, or an error message if the file is not found.
def delete_file(filename: str) -> str:
    path = get_file_path(filename)

    if not path.is_file():
        return "File not found."

    path.unlink()

    return f"File '{filename}' deleted successfully."