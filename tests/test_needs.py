import pytest
from factories import ticket

from rebooking_agent.needs import qualifies, wants


@pytest.mark.parametrize("cancelled, expected", [
    ("2026-11-16T23:00:00Z", True),
    ("2026-10-17T10:00:00Z", True),
    ("2026-10-16T10:00:00Z", False),
    ("", False),
])
def test_cancellation_within_30_days(cancelled, expected):
    assert qualifies(ticket(host_cancelled_at=cancelled)) is expected


@pytest.mark.parametrize("message", [
    "The key box is empty.",
    "The door code is wrong.",
    "There was no one at the door to let us in.",
])
def test_no_access_qualifies(message):
    assert qualifies(ticket(host_cancelled_at="", guest_message=message))


def test_unreachable_host_needs_no_later_reply():
    silent = {"host_cancelled_at": "", "guest_message": "The host is not answering."}
    assert qualifies(ticket(**silent))
    assert qualifies(ticket(**silent, host_last_reply_at="2026-11-14T10:00:00Z"))
    assert not qualifies(ticket(**silent, host_last_reply_at="2026-11-16T20:00:00Z"))


@pytest.mark.parametrize("requested, message, expected", [
    ("refund", "Please find us another flat.", "rebooking"),
    ("rebooking", "Just give me my money back.", "refund"),
    ("callback", "Ring me. I want a refund.", "refund"),
    ("callback", "Ring me, I am furious.", "rebooking"),
    ("other", "What happens now?", "rebooking"),
    ("refund", "Refund us. We do not want another apartment.", "refund"),
    ("rebooking", "I do not want a refund, find me another room.", "rebooking"),
    ("refund", "What happens now?", "refund"),
])
def test_message_comes_before_request_type(requested, message, expected):
    assert wants(ticket(guest_requested=requested, guest_message=message)) == expected
