import csv
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from dotenv import load_dotenv

load_dotenv()

S_EM = os.getenv("S_USER_EM")
S_AP = os.getenv("S_USER_AP")

# the subject for the email is filled inside the placeholder
SUBJECT = "..."

# the body for  the email is filled inside the placeholder
BODY = "..."

# Server Settings
server = smtplib.SMTP("smtp.gmail.com", 587)
server.starttls()
server.login(S_EM, S_AP)

# From a csv file import recipients

with open("temp.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        # Take emails from the file.
        email = row["email"].strip()
        name = row["name"].strip() or "..."

        msg = MIMEMultipart()

        msg["From"] = S_EM
        #        print("From" , msg['From'])
        msg["To"] = email
        #        print("To", msg['To'])
        msg["Subject"] = SUBJECT

        msg.attach(MIMEText(BODY.format(name=name), "plain"))
        print(msg)

        server.sendmail(S_EM, email, msg.as_string())

        print(f"Sent email to {name} | {email} ")

# server.quit()
print("Finished Emailing")
