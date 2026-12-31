import csv
import os
import smtplib
from email.message import EmailMessage

# Fill these in. {name} in the body becomes the person's name.
SUBJECT = "..."
BODY = "..."


def send_all(server, sender, recipients):
    """Send to everyone, and return the addresses that failed with the reason."""
    failed = []
    for row in recipients:
        email = (row["email"] or "").strip()
        name = (row["name"] or "").strip() or "there"
        if not email:
            continue

        msg = EmailMessage()
        try:
            msg["From"] = sender
            msg["To"] = email
            msg["Subject"] = SUBJECT
            msg.set_content(BODY.replace("{name}", name))
            server.send_message(msg)
        except (smtplib.SMTPResponseException, smtplib.SMTPRecipientsRefused, ValueError) as err:
            # One bad address must not stop the rest
            failed.append((email, err))
            print(f"FAILED  {email}: {err}")
        else:
            print(f"Sent to {name} | {email}")
    return failed


def main():
    from dotenv import load_dotenv

    load_dotenv()
    if "..." in (SUBJECT, BODY):
        raise SystemExit("Fill in SUBJECT and BODY at the top of masem.py first.")

    sender = os.environ["S_USER_EM"]
    with open("temp.csv", newline="", encoding="utf-8-sig") as f:
        recipients = list(csv.DictReader(f))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender, os.environ["S_USER_AP"])
        failed = send_all(server, sender, recipients)

    print(f"Finished. {len(failed)} failed.")


if __name__ == "__main__":
    main()
