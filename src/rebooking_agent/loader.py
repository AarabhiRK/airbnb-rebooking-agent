"""Reads the ticket and listing files."""

import csv
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from .models import Listing, Ticket, TicketMessage

TICKET_COLUMNS = (
    "ticket_id", "reservation_id", "guest_message", "opened_at", "neighborhood", "bedrooms",
    "party_size", "check_in_date", "check_out_date", "nightly_price", "total_paid",
    "host_cancelled_at", "host_last_reply_at", "guest_requested",
)
LISTING_COLUMNS = (
    "listing_id", "neighborhood", "bedrooms", "max_guests", "nightly_price", "available_from",
    "available_to", "status",
)
REQUESTS = {"refund", "rebooking", "callback", "other"}
OUTCOMES = {"safety", "refund", "rebooking"}
STATUSES = {"available", "on_hold", "booked"}


class InputError(Exception):
    """The file cannot be used, so the run must stop before any action."""


class RowError(Exception):
    """One row has a bad value."""


def _read(path, columns):
    """Return only the named columns, so nothing else can reach a decision."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            missing = [name for name in columns if name not in (reader.fieldnames or [])]
            if missing:
                raise InputError(f"{path}: missing column(s): {', '.join(missing)}")
            return [{name: (row[name] or "").strip() for name in columns} for row in reader]
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise InputError(f"{path}: cannot be read ({type(error).__name__})") from error


def _require_unique(path, rows, column):
    seen = set()
    for row in rows:
        value = row[column]
        if value and value in seen:
            raise InputError(f"{path}: duplicate {column} {value}")
        seen.add(value)


def _text(row, column):
    value = row[column].strip()
    if not value:
        raise RowError(f"{column} is missing")
    return value


def _whole(row, column, minimum):
    try:
        value = int(row[column])
    except ValueError:
        raise RowError(f"{column} is not a whole number") from None
    if value < minimum:
        raise RowError(f"{column} is too small")
    return value


def _money(row, column):
    try:
        value = Decimal(row[column])
    except InvalidOperation:
        raise RowError(f"{column} is not an amount") from None
    if not value.is_finite() or value <= 0:
        raise RowError(f"{column} must be above 0")
    return value


def _date(row, column):
    try:
        return date.fromisoformat(row[column])
    except ValueError:
        raise RowError(f"{column} is not a date") from None


def _time(row, column, required=False):
    if not row[column] and not required:
        return None
    try:
        value = datetime.fromisoformat(row[column])
    except ValueError:
        raise RowError(f"{column} is not a time") from None
    if value.tzinfo is None:
        raise RowError(f"{column} has no timezone")
    return value


def _choice(row, column, allowed):
    if row[column] not in allowed:
        raise RowError(f"{column} is not a known value")
    return row[column]


def load_ticket_rows(path):
    rows = _read(path, TICKET_COLUMNS)
    _require_unique(path, rows, "ticket_id")
    _require_unique(path, rows, "reservation_id")
    return rows


def load_expected(path):
    """Read expected outcomes. Only `check` may use this."""
    expected = {}
    for row in _read(path, ("ticket_id", "expected_outcome")):
        if row["expected_outcome"] not in OUTCOMES:
            raise InputError(f"{path}: bad expected_outcome for {row['ticket_id']}")
        expected[row["ticket_id"]] = row["expected_outcome"]
    return expected


def parse_message(row):
    return TicketMessage(
        _text(row, "ticket_id"), _text(row, "reservation_id"), _text(row, "guest_message"))


def parse_ticket(row):
    check_in, check_out = _date(row, "check_in_date"), _date(row, "check_out_date")
    if check_out <= check_in:
        raise RowError("check_out_date is not after check_in_date")
    return Ticket(
        ticket_id=_text(row, "ticket_id"),
        reservation_id=_text(row, "reservation_id"),
        message=_text(row, "guest_message"),
        opened_at=_time(row, "opened_at", required=True),
        neighborhood=_text(row, "neighborhood"),
        bedrooms=_whole(row, "bedrooms", 0),
        party_size=_whole(row, "party_size", 1),
        check_in=check_in,
        check_out=check_out,
        nightly_price=_money(row, "nightly_price"),
        total_paid=_money(row, "total_paid"),
        host_cancelled_at=_time(row, "host_cancelled_at"),
        host_last_reply_at=_time(row, "host_last_reply_at"),
        requested=_choice(row, "guest_requested", REQUESTS),
    )


def parse_listing(row):
    listing_id = _text(row, "listing_id")
    if not re.fullmatch(r"LST-\d{6}", listing_id) or not 100001 <= int(listing_id[4:]) <= 100450:
        raise RowError("listing_id is not an open listing")
    start, end = _date(row, "available_from"), _date(row, "available_to")
    if end < start:
        raise RowError("available_to is before available_from")
    return Listing(
        listing_id=listing_id,
        neighborhood=_text(row, "neighborhood"),
        bedrooms=_whole(row, "bedrooms", 0),
        max_guests=_whole(row, "max_guests", 1),
        nightly_price=_money(row, "nightly_price"),
        available_from=start,
        available_to=end,
        status=_choice(row, "status", STATUSES),
    )


def load_listings(path):
    """Return the usable listings and the IDs of skipped rows."""
    rows = _read(path, LISTING_COLUMNS)
    _require_unique(path, rows, "listing_id")
    listings, skipped = [], []
    for row in rows:
        try:
            listings.append(parse_listing(row))
        except RowError:
            skipped.append(row["listing_id"] or "(no ID)")
    return listings, skipped
