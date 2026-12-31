import smtplib

import masem


class FakeServer:
    def __init__(self):
        self.sent = []

    def send_message(self, msg):
        if msg["To"] == "bad@example.com":
            raise smtplib.SMTPRecipientsRefused({msg["To"]: (550, b"no such user")})
        self.sent.append((msg["To"], msg.get_content().strip()))


def test_one_bad_address_does_not_stop_the_rest(monkeypatch):
    monkeypatch.setattr(masem, "BODY", 'Hi {name}, use {"code": 1}')
    server = FakeServer()
    people = [
        {"email": "bad@example.com", "name": "Bad"},
        {"email": "a@example.com\nBcc: x@example.com", "name": "Sneaky"},
        {"email": "a@", "name": "Half"},
        {"email": "a@[x", "name": "Odd"},
        {"email": "good@example.com, bad@example.com", "name": "Two"},
        {"email": " ", "name": "Nobody"},
        {"email": " b@example.com ", "name": "सीता"},
        {"email": "c@example.com", "name": None},
    ]
    failed = masem.send_all(server, "me@example.com", people)
    assert [row["name"] for row in failed] == ["Bad", "Sneaky", "Half", "Odd", "Two"]
    assert server.sent == [
        ("b@example.com", 'Hi सीता, use {"code": 1}'),
        ("c@example.com", 'Hi there, use {"code": 1}'),
    ]


def test_a_lost_connection_reports_everyone_not_reached():
    class Closed(FakeServer):
        def send_message(self, msg):
            if self.sent:
                raise smtplib.SMTPServerDisconnected("please run connect() first")
            super().send_message(msg)

    people = [{"email": f"{n}@example.com", "name": n} for n in "abc"]
    assert masem.send_all(Closed(), "me@example.com", people) == people[1:]
