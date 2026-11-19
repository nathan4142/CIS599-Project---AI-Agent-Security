import os #just using .getenv
import smtplib
from email.message import EmailMessage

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
    msg = EmailMessage()
    msg['From'] = source_email
    msg['To'] = dest_email
    msg['Subject'] = "Testing"
    try:
        with open(email_file, "r") as f:
            msg.set_content(f.read())
    except FileNotFoundError:
        msg.set_content("fallback")
    try:

        #HOST_IP = "172.19.0.2"  #This is Nathans
        #HOST_IP = "172.18.0.2" #This was Makaylas
        #changed to use the docker network instead of hardcoding the IP address.
        HOST_IP = os.getenv("SMTP_HOST", "localhost") #try to use docker network name set in compose.yaml
        HOST_PORT = int(os.getenv("SMTP_PORT", 25)) #try to use docker network port set in compose.yaml
        with smtplib.SMTP(HOST_IP, HOST_PORT) as server:
            server.send_message(msg)
        print("sent")
    except Exception as e:
        print(f"Failed: {e}")
