import subprocess

# The email path
#EMAIL_PATH = "/smtp"
EMAIL_PATH = ""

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
    command = [
        "perl -I /usr/lib/x86_64-linux-gnu/perl5 ./smtp-cli",
        "--verbose",
        "--server", "localhost",
        "--port=2525"
        "--from", source_email,
        "--to", dest_email,
        "--data", full_file,
        "--missing-modules-ok"
    ]
    try:
        subprocess.run(command, check=True)
        print("Success")
        return 1
    except FileNotFoundError:
        return -1
    except subprocess.CalledProcessError as e:
        print(f"Failed with code {e.returncode}")
        return 0

