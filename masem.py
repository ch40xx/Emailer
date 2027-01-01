import csv
import os
import re
import smtplib
from email.message import EmailMessage

# Fill these in. {name} in the body becomes the person's name.
SUBJECT = "..."
BODY = "..."

ONE_ADDRESS = re.compile(r"[^@\s,;<>\[\]]+@[^@\s,;<>\[\]]+\.[^@\s,;<>\[\]]+")


def send_all(server, sender, recipients):
    """Send to everyone, and return the rows that were not sent."""
    failed = []
    for row in recipients:
        email = (row["email"] or "").strip()
        name = (row["name"] or "").strip() or "there"
        if not email:
            continue

        msg = EmailMessage()
        try:
            if not ONE_ADDRESS.fullmatch(email):
                raise ValueError("not a single email address")
            msg["From"] = sender
            msg["To"] = email
            msg["Subject"] = SUBJECT
            msg.set_content(BODY.replace("{name}", name))
            server.send_message(msg)
        except (OSError, ValueError) as err:  # OSError covers every smtplib error
            # One bad address must not stop the rest. If the connection is lost, the rest end up here
            failed.append({"email": email, "name": row["name"]})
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

    if failed:
        with open("temp_not_sent.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, ["email", "name"])
            writer.writeheader()
            writer.writerows(failed)
        print(f"{len(failed)} not sent, saved in temp_not_sent.csv.")
    print("Finished.")


if __name__ == "__main__":
    main()
