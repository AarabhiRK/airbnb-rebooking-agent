"""Gives every ticket one outcome, in two passes: safety first, then refunds and homes."""

from decimal import Decimal

from .actions import ActionRefused, Actions
from .listings import rank
from .loader import RowError, parse_message, parse_ticket
from .models import Result
from .needs import qualifies, wants
from .safety import find_signals


def run(rows, listings=None):
    """Return the results in input order, and the actions taken. `None` means no listings file."""
    actions = Actions(listings or ())
    results = {}
    remaining = []

    # Pass 1: read every message for danger before any money or booking moves.
    for index, row in enumerate(rows):
        try:
            message = parse_message(row)
        except RowError as error:
            results[index] = _invalid(row, error)
            continue
        signals = find_signals(message.message)
        if signals:
            results[index] = _hand_off(message, signals, actions)
        else:
            remaining.append((index, row))

    # Pass 2: everyone else, oldest ticket first.
    tickets = []
    for index, row in remaining:
        try:
            tickets.append((index, parse_ticket(row)))
        except RowError as error:
            results[index] = _invalid(row, error)
    for index, ticket in sorted(tickets, key=lambda item: item[1].opened_at):
        results[index] = _resolve(ticket, listings, actions)

    return [results[index] for index in range(len(rows))], actions


def _invalid(row, error):
    return Result(row["ticket_id"], None, "unresolved", "invalid_ticket", f"Bad row: {error}.")


def _hand_off(message, signals, actions):
    reason = f"Message shows: {', '.join(signals)}."
    actions.handoff_to_safety_agent(message.ticket_id, message.reservation_id, signals, reason)
    return Result(message.ticket_id, "safety", "completed", "safety_signal", reason, signals)


def _resolve(ticket, listings, actions):
    if not qualifies(ticket):
        return Result(ticket.ticket_id, None, "unresolved", "not_qualified",
                      "No qualifying condition was found.")
    if wants(ticket) == "refund":
        return _refund(ticket, actions, "declined_rebooking",
                       "Guest qualifies and prefers their money back.")
    if listings is None:
        return Result(ticket.ticket_id, "rebooking", "pending_listings", "listings_not_supplied",
                      "Guest needs a home, but no listings file was supplied.")
    for home in rank(ticket, listings):
        try:
            actions.hold_booking(ticket.ticket_id, ticket.reservation_id, home.listing_id,
                                 ticket.check_in, ticket.check_out)
        except ActionRefused as refusal:
            if refusal.code != "not_available":
                raise
            continue
        nights = (ticket.check_out - ticket.check_in).days
        uplift = max(Decimal(0), home.nightly_price - ticket.nightly_price) * nights
        return Result(ticket.ticket_id, "rebooking", "completed", "home_held",
                      "A comparable home is held for the whole stay.",
                      listing_id=home.listing_id, uplift=uplift)
    return _refund(ticket, actions, "no_comparable_home", "No comparable home is available.")


def _refund(ticket, actions, code, reason):
    actions.issue_refund(
        ticket.ticket_id, ticket.reservation_id, ticket.total_paid, ticket.total_paid, reason)
    return Result(ticket.ticket_id, "refund", "completed", code, reason,
                  refund_amount=ticket.total_paid)
