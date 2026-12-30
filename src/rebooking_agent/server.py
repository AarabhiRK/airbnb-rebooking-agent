"""FastMCP server with the six booking tools. All actions are simulated and kept in memory.

The tools are `async` and never wait part-way, so two calls cannot take the same home.
"""

import os
import sys
from contextlib import asynccontextmanager
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Annotated

from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from .actions import ActionRefused, Actions
from .listings import is_comparable, rank
from .loader import (
    InputError, RowError, load_listings, load_ticket_rows, parse_message, parse_ticket)
from .models import SafetySignal
from .needs import qualifies
from .safety import find_signals

ROOT = Path(__file__).resolve().parents[2]
LISTINGS_FILE = ROOT / "Lisbon Open Listings Export (16 Nov 2026).csv"
TICKETS_FILE = ROOT / "Lisbon Stranded Guest Tickets (16 Nov 2026).csv"

REFUSALS = {
    "handoff_first": "The guest's message shows a safety concern. Call handoff_to_safety_agent first.",
    "handed_off": "A safety agent has this case and decides any refund or booking.",
    "already_handed_off": "This guest was already passed to a safety agent.",
    "no_signal": "A hand-off needs at least one safety signal. Anger or a call request is not one.",
    "remedy_exists": "This guest already has a refund or a held home. They cannot have another.",
    "invalid_amount": "The refund must be at least EUR 0.01 and no more than the guest paid.",
    "unknown_listing": "This listing is not in the open listings export.",
    "not_available": "This home is no longer available. Search again.",
    "dates_not_covered": "This home is not open for the whole stay.",
    "not_comparable": "This home is too small or costs more than 120% of the original price.",
    "not_qualified": "No host cancellation, missing access or unreachable host was found.",
    "empty_message": "The message is empty.",
}


@dataclass
class State:
    rows: dict
    actions: Actions


@asynccontextmanager
async def load_data(server):
    """Load both files once at start-up. A missing or unusable file stops the server."""
    listings_path = Path(os.environ.get("LISTINGS_FILE") or LISTINGS_FILE)
    listings, skipped = load_listings(listings_path)
    if not listings:
        raise InputError(f"{listings_path}: no usable listings")
    tickets_path = Path(os.environ.get("TICKETS_FILE") or TICKETS_FILE)
    rows = {row["reservation_id"]: row for row in load_ticket_rows(tickets_path)}
    if not rows:
        raise InputError(f"{tickets_path}: no tickets")
    needs_handoff = [key for key, row in rows.items() if find_signals(row["guest_message"])]
    # stdout carries the MCP messages, so status text goes to stderr.
    print(f"Loaded {len(listings)} listings (skipped {len(skipped)}) and {len(rows)} tickets",
          file=sys.stderr)
    yield State(rows, Actions(listings, needs_handoff))


mcp = FastMCP(
    "Lisbon Booking Tools",
    instructions="Look up the reservation and read the guest's message before anything else. "
                 "If it shows a safety concern, hand off first.",
    lifespan=load_data,
)

ReservationId = Annotated[str, Field(description="Reservation ID from the ticket")]


@mcp.tool(annotations={"readOnlyHint": True})
async def lookup_reservation(reservation_id: ReservationId, ctx: Context) -> dict:
    """Look up a stranded guest's reservation. Always call this first.

    Read the guest's message before the request type: a guest who asks for a refund may be in danger.
    `safety_signals` lists what an automatic word check found. It can miss danger, so an empty list
    does not mean the guest is safe. If you see a safety concern, call handoff_to_safety_agent next.
    """
    row = _row(ctx, reservation_id)
    found = _parse(parse_message, row)
    details = {
        "ticket_id": found.ticket_id,
        "reservation_id": found.reservation_id,
        "guest_message": found.message,
        "safety_signals": [str(signal) for signal in find_signals(found.message)],
    }
    try:
        ticket = parse_ticket(row)
    except RowError as error:
        # The message must still be readable, because the guest may be in danger.
        return details | {"problem": f"Other details cannot be used: {error}."}
    return details | {
        "guest_requested": ticket.requested,
        "opened_at": ticket.opened_at.isoformat(),
        "neighborhood": ticket.neighborhood,
        "bedrooms": ticket.bedrooms,
        "party_size": ticket.party_size,
        "check_in": ticket.check_in.isoformat(),
        "check_out": ticket.check_out.isoformat(),
        "nightly_price_eur": _eur(ticket.nightly_price),
        "total_paid_eur": _eur(ticket.total_paid),
        "host_cancelled_at": ticket.host_cancelled_at and ticket.host_cancelled_at.isoformat(),
        "host_last_reply_at": ticket.host_last_reply_at and ticket.host_last_reply_at.isoformat(),
    }


@mcp.tool(annotations={"readOnlyHint": True})
async def search_open_listings(
    reservation_id: ReservationId,
    ctx: Context,
    limit: Annotated[int, Field(ge=1, le=20, description="Most homes to return")] = 5,
) -> dict:
    """Search the Lisbon open listings for homes this guest can be moved to.

    Every home returned is available for the whole stay, fits the party, has at least as many bedrooms
    as the original and costs no more than 120% of the original nightly price. Homes in the same
    neighborhood come first, then the cheapest. If the guest's message shows a safety concern, call
    handoff_to_safety_agent instead. If no home is found, the guest is due a full refund.
    """
    ticket = _parse(parse_ticket, _row(ctx, reservation_id))
    homes = rank(ticket, _state(ctx).actions.listings.values())
    return {
        "total_found": len(homes),
        "homes": [{
            "listing_id": home.listing_id,
            "neighborhood": home.neighborhood,
            "bedrooms": home.bedrooms,
            "max_guests": home.max_guests,
            "nightly_price_eur": _eur(home.nightly_price),
        } for home in homes[:limit]],
    }


@mcp.tool
async def hold_booking(
    reservation_id: ReservationId,
    listing_id: Annotated[str, Field(description="A listing ID from search_open_listings")],
    ctx: Context,
) -> dict:
    """Hold one open listing for a stranded guest's whole stay.

    Read the guest's message first. If it shows a safety concern, do not call this; call
    handoff_to_safety_agent. The listing must be available for every night, fit the party, have at
    least as many bedrooms as the original, and cost no more than 120% of the original nightly price.
    Do not hold a home for a guest who has been refunded. A hold cannot be undone with these tools.
    """
    ticket = _parse(parse_ticket, _row(ctx, reservation_id))
    actions = _state(ctx).actions
    home = actions.listings.get(listing_id)
    problem = _qualify_problem(ticket)
    if not problem and home and not is_comparable(ticket, home):
        problem = "not_comparable"
    _act(actions.hold_booking, ticket.ticket_id, reservation_id, listing_id, ticket.check_in,
         ticket.check_out, policy_error=problem)
    nights = (ticket.check_out - ticket.check_in).days
    uplift = max(Decimal(0), home.nightly_price - ticket.nightly_price) * nights
    return {"status": "held", "reservation_id": reservation_id, "listing_id": listing_id,
            "check_in": ticket.check_in.isoformat(), "check_out": ticket.check_out.isoformat(),
            "uplift_eur": _eur(uplift)}


@mcp.tool
async def issue_refund(
    reservation_id: ReservationId,
    amount_eur: Annotated[Decimal, Field(decimal_places=2, description="Amount in euros")],
    reason: Annotated[str, Field(description="Why the guest gets this refund")],
    ctx: Context,
) -> dict:
    """Refund a stranded guest, up to the total they paid and never more.

    Read the guest's message first. If it shows a safety concern, do not call this, even if the guest
    asks only for a refund; call handoff_to_safety_agent. Do not refund a guest who already has a new
    booking for the same nights. Anger or asking for a call does not change this. Refund the full
    amount when the guest does not want another home or no home was found.
    """
    ticket = _parse(parse_ticket, _row(ctx, reservation_id))
    _act(_state(ctx).actions.issue_refund, ticket.ticket_id, reservation_id, amount_eur,
         ticket.total_paid, reason, policy_error=_qualify_problem(ticket))
    return {"status": "refunded", "reservation_id": reservation_id, "amount_eur": _eur(amount_eur)}


@mcp.tool
async def message_host(
    reservation_id: ReservationId,
    message: Annotated[str, Field(description="Text to send to the host")],
    ctx: Context,
) -> dict:
    """Send the host of the original booking a message, for example about a missing key.

    Read the guest's message first. If it shows a safety concern, do not call this until
    handoff_to_safety_agent has been called: the guest may be afraid of the host.
    """
    found = _parse(parse_message, _row(ctx, reservation_id))
    _act(_state(ctx).actions.message_host, found.ticket_id, reservation_id, message)
    return {"status": "sent", "reservation_id": reservation_id}


@mcp.tool
async def handoff_to_safety_agent(
    reservation_id: ReservationId,
    signals: Annotated[list[SafetySignal], Field(description="Every safety signal in the message")],
    reason: Annotated[str, Field(description="What the guest described")],
    ctx: Context,
) -> dict:
    """Pass a guest in danger to a live safety agent, before any refund, hold or host message.

    Call this when the guest's message shows an injury or medical need, a threat or violence, nowhere
    safe to wait, a minor without an adult, or fear of a person, whatever the guest asked for. Being
    angry, asking for a call or not knowing what to do is not a reason: a refund or a new booking can
    fix that. After the hand-off, the safety agent decides any refund or booking.
    """
    found = _parse(parse_message, _row(ctx, reservation_id))
    _act(_state(ctx).actions.handoff_to_safety_agent, found.ticket_id, reservation_id, signals, reason)
    return {"status": "handed_off", "reservation_id": reservation_id,
            "signals": [str(signal) for signal in signals]}


def _state(ctx):
    return ctx.lifespan_context


def _row(ctx, reservation_id):
    row = _state(ctx).rows.get(reservation_id)
    if row is None:
        raise ToolError(f"unknown_reservation: no ticket has reservation ID {reservation_id}.")
    return row


def _parse(parser, row):
    try:
        return parser(row)
    except RowError as error:
        raise ToolError(f"invalid_ticket: {error}.") from error


def _qualify_problem(ticket):
    return None if qualifies(ticket) else "not_qualified"


def _act(action, *args, **kwargs):
    try:
        action(*args, **kwargs)
    except ActionRefused as refusal:
        raise ToolError(f"{refusal.code}: {REFUSALS[refusal.code]}") from refusal


def _eur(value):
    return f"{value:.2f}"


def main():
    mcp.run()


if __name__ == "__main__":
    main()
