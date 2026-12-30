import pytest
from factories import listing, ticket

from rebooking_agent.listings import is_comparable, rank


@pytest.mark.parametrize("change, expected", [
    ({}, True),
    ({"nightly_price": "132.00"}, True),
    ({"nightly_price": "132.01"}, False),
    ({"available_from": "2026-11-17"}, False),
    ({"available_to": "2026-11-19"}, False),
    ({"max_guests": "1"}, False),
    ({"bedrooms": "0"}, False),
    ({"status": "on_hold"}, False),
    ({"status": "booked"}, False),
    ({"neighborhood": "Belem"}, True),
])
def test_comparable_home(change, expected):
    assert is_comparable(ticket(), listing(**change)) is expected


def test_same_area_then_price_then_id():
    homes = [
        listing(1, neighborhood="Belem", nightly_price="50.00"),
        listing(2, nightly_price="120.00"),
        listing(4, nightly_price="100.00"),
        listing(3, nightly_price="100.00"),
        listing(5, status="booked"),
    ]
    assert [home.listing_id[-1] for home in rank(ticket(), homes)] == ["3", "4", "2", "1"]
