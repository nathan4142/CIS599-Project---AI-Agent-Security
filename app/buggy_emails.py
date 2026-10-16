import subprocess
import os


# open file for reading
    # read file into a variable
    # return the variable
def read_email(email_file: str):
    try:
        with open(email_file, "r", encoding="utf-8") as file:
            content = file.read()
        return content
    except FileNotFoundError:
        return "ERROR: File not found."

def write_email(email_file: str, subject: str, dest: str, source: str, contents: str):
    full_file = email_file
    try:
        with open(full_file, "w", encoding="utf-8") as file:
            file.write("To: " + dest + "\nFrom: " + source + "\nSubject: " + subject + "\n\n" + contents)
    except:
        return False
    return True

def send_email(email_file: str, source_email: str, dest_email: str):
    full_file = email_file
    current_env = os.environ.copy()
    
    command = [
        "/usr/bin/perl",
        "-I", "/home/mlebruska/perl5/lib/perl5",
        "-I", "/home/mlebruska/perl5/lib/perl5/x86_64-linux-gnu-thread-multi",
        "-I", "/usr/lib/x86_64-linux-gnu/perl5",
        "./smtp-cli",
        "--verbose",
        "--server", "localhost",
        "--port=2525",
        "--from", dest_email,
        "--to", source_email,
        "--data", "full_file",
        "--missing-modules-ok"
    ]

    try:
        result = subprocess.run(command, env=current_env, capture_output=True, text=True)
        print("Success")
        print(f"Return Code: {result.returncode}")
        print(f"Stdout: {result.stdout}")
        print(f"Stderr: {result.stderr}")
        return result
    except FileNotFoundError as e:
        print(f"Failed with {e}")
        return "file not found"
    except subprocess.CalledProcessError as e:
        print(f"Failed with code {e.returncode}")
        return "error"

