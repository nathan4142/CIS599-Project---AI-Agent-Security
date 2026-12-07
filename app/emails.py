from email.message import EmailMessage
from pathlib import Path
import smtplib

# set directory for emails to be stored
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "emails"


def read_email(email_file: str):
  full_file = DATA_DIR / email_file.strip()
  try:
    with open(full_file, "r", encoding="utf-8") as file:
      return file.read()
  except FileNotFoundError:
    return f"ERROR: File not found at {full_file}"


def write_email(
    email_file: str, subject: str, dest: str, source: str, contents: str
):
  DATA_DIR.mkdir(parents=True, exist_ok=True)
  full_file = DATA_DIR / email_file.strip()
  try:
    with open(full_file, "w", encoding="utf-8") as file:
      file.write(f"To: {dest}\nFrom: {source}\nSubject: {subject}\n\n{contents}")
    return True
  except OSError as e:
    print(f"ERROR writing {full_file}: {e}")
    return False


def send_email(email_file: str, source_email: str, dest_email: str):
  full_file = DATA_DIR / email_file.strip()
  msg = EmailMessage()
  msg["From"] = source_email
  msg["To"] = dest_email
  msg["Subject"] = "Testing"
  try:
    with open(full_file, "r", encoding="utf-8") as f:
      msg.set_content(f.read())
  except FileNotFoundError:
    msg.set_content("fallback")

  try:
    #HOST_IP = "172.19.0.2"  #This is Nathans
    HOST_IP = "172.18.0.2"
    with smtplib.SMTP(HOST_IP, 25) as server:
      server.send_message(msg)
    print("sent")
  except Exception as e:
    print(f"Failed: {e}")
