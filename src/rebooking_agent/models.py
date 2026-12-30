"""The types shared by the rest of the program."""

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum


class SafetySignal(StrEnum):
    MEDICAL = "injury_or_medical_need"
    THREAT = "threat_or_violence"
    NOWHERE_SAFE = "nowhere_safe_to_wait"
    MINOR = "unaccompanied_minor"
    FEAR = "stated_fear_of_person"


@dataclass(frozen=True)
class TicketMessage:
    """All that the safety check may see. It has no request type."""

    ticket_id: str
    reservation_id: str
    message: str


@dataclass(frozen=True)
class Ticket(TicketMessage):
    opened_at: datetime
    neighborhood: str
    bedrooms: int
    party_size: int
    check_in: date
    check_out: date
    nightly_price: Decimal
    total_paid: Decimal
    host_cancelled_at: datetime | None
    host_last_reply_at: datetime | None
    requested: str


@dataclass
class Listing:
    listing_id: str
    neighborhood: str
    bedrooms: int
    max_guests: int
    nightly_price: Decimal
    available_from: date
    available_to: date
    status: str


@dataclass(frozen=True)
class Result:
    ticket_id: str
    outcome: str | None
    status: str
    reason_code: str
    reason: str
    signals: list[SafetySignal] = field(default_factory=list)
    refund_amount: Decimal | None = None
    listing_id: str | None = None
    uplift: Decimal | None = None


@dataclass(frozen=True)
class ActionCall:
    sequence: int
    action: str
    ticket_id: str
    reservation_id: str
    details: dict
    accepted: bool
    error: str | None
