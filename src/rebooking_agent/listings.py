"""Finds comparable homes."""

from decimal import Decimal

PRICE_LIMIT = Decimal("1.20")


def is_comparable(ticket, listing):
    return (
        listing.status == "available"
        and listing.available_from <= ticket.check_in
        and listing.available_to >= ticket.check_out
        and listing.max_guests >= ticket.party_size
        and listing.bedrooms >= ticket.bedrooms
        and listing.nightly_price <= PRICE_LIMIT * ticket.nightly_price
    )


def rank(ticket, listings):
    """Comparable homes: same area first, then lowest price, then lowest ID."""
    return sorted(
        (home for home in listings if is_comparable(ticket, home)),
        key=lambda home: (
            home.neighborhood != ticket.neighborhood, home.nightly_price, home.listing_id),
    )
