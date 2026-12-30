"""Invented tickets and listings. Nothing here is copied from the real ticket file."""

import csv

from rebooking_agent.loader import parse_listing, parse_ticket


def ticket_row(number=1, **changes):
    row = {
        "ticket_id": f"TEST-{number}",
        "opened_at": f"2026-11-16T14:{number:02d}:00Z",
        "reservation_id": f"TEST-RES-{number}",
        "guest_name": "Invented Person",
        "neighborhood": "Alfama",
        "bedrooms": "1",
        "party_size": "2",
        "check_in_date": "2026-11-16",
        "check_out_date": "2026-11-20",
        "nightly_price": "110.00",
        "total_paid": "440.00",
        "host_cancelled_at": "2026-11-16T08:00:00Z",
        "host_last_reply_at": "",
        "guest_requested": "refund",
        "guest_message": "Our stay was cancelled. A refund is fine.",
    }
    return row | changes


def ticket(**changes):
    return parse_ticket(ticket_row(**changes))


def listing_row(number=1, **changes):
    row = {
        "listing_id": f"LST-{100000 + number}",
        "neighborhood": "Alfama",
        "bedrooms": "1",
        "max_guests": "2",
        "nightly_price": "120.00",
        "available_from": "2026-11-16",
        "available_to": "2026-11-20",
        "status": "available",
    }
    return row | changes


def listing(number=1, **changes):
    return parse_listing(listing_row(number, **changes))


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return str(path)
