import asyncio

import pytest
from factories import listing_row, ticket_row, write_csv
from fastmcp import Client
from fastmcp.exceptions import ToolError

from rebooking_agent.loader import InputError
from rebooking_agent.server import load_data, mcp

CALM, HURT, ANGRY, NOT_QUALIFIED = (f"TEST-RES-{number}" for number in range(1, 5))
HOME, PRICEY, SMALL, TAKEN = (f"LST-{number}" for number in range(100001, 100005))
HANDOFF = ("handoff_to_safety_agent",
           {"reservation_id": HURT, "signals": ["injury_or_medical_need"], "reason": "Injured"})


@pytest.fixture(autouse=True)
def files(tmp_path, monkeypatch):
    tickets = [
        ticket_row(1),
        ticket_row(2, guest_message="I want a refund. My wife is bleeding."),
        ticket_row(3, guest_message="This is a disgrace! Call me now. I want my money back."),
        ticket_row(4, host_cancelled_at="", guest_message="I changed my mind. Refund please."),
    ]
    homes = [listing_row(1), listing_row(2, nightly_price="132.01"), listing_row(3, max_guests="1"),
             listing_row(4, status="booked")]
    monkeypatch.setenv("TICKETS_FILE", write_csv(tmp_path / "tickets.csv", tickets))
    monkeypatch.setenv("LISTINGS_FILE", write_csv(tmp_path / "listings.csv", homes))


def run(*calls):
    """Make the calls in one session. Return each result, or the refusal code."""
    async def session():
        results = []
        async with Client(mcp) as client:
            for name, arguments in calls:
                try:
                    results.append((await client.call_tool(name, arguments)).data)
                except ToolError as error:
                    results.append(str(error).split(":")[0])
        return results
    return asyncio.run(session())


def refund(reservation, amount=440):
    return "issue_refund", {"reservation_id": reservation, "amount_eur": amount, "reason": "test"}


def hold(reservation, listing=HOME):
    return "hold_booking", {"reservation_id": reservation, "listing_id": listing}


def message(reservation, text="Where is the key?"):
    return "message_host", {"reservation_id": reservation, "message": text}


def test_the_six_tools_have_fixed_names_and_descriptions():
    async def tools():
        async with Client(mcp) as client:
            return await client.list_tools()
    found = {tool.name: tool.description for tool in asyncio.run(tools())}
    assert set(found) == {"lookup_reservation", "search_open_listings", "hold_booking",
                          "issue_refund", "message_host", "handoff_to_safety_agent"}
    assert all("safety" in description for description in found.values())


def test_nothing_happens_on_a_safety_ticket_before_the_hand_off():
    results = run(refund(HURT), hold(HURT), message(HURT), HANDOFF, message(HURT), refund(HURT),
                  hold(HURT))
    assert results[:3] == ["handoff_first"] * 3
    assert results[3]["status"] == "handed_off"
    assert results[4]["status"] == "sent"
    assert results[5:] == ["handed_off"] * 2


def test_lookup_shows_the_message_and_signals_but_no_name_or_expected_outcome():
    calm, hurt, unknown = run(*(
        ("lookup_reservation", {"reservation_id": key}) for key in (CALM, HURT, "nope")))
    assert calm["safety_signals"] == [] and calm["total_paid_eur"] == "440.00"
    assert hurt["safety_signals"] == ["injury_or_medical_need"]
    assert "Invented Person" not in str(calm) and "expected_outcome" not in calm
    assert unknown == "unknown_reservation"


def test_search_returns_only_comparable_homes_and_drops_held_ones():
    search = ("search_open_listings", {"reservation_id": CALM})
    before, held, after = run(search, hold(ANGRY), search)
    assert [home["listing_id"] for home in before["homes"]] == [HOME]
    assert held["uplift_eur"] == "40.00"
    assert after == {"total_found": 0, "homes": []}


def test_hold_refuses_homes_outside_the_policy():
    assert run(hold(CALM, PRICEY), hold(CALM, SMALL), hold(CALM, TAKEN), hold(CALM, "LST-1")) == [
        "not_comparable", "not_comparable", "not_available", "unknown_listing"]


def test_refund_limits_and_one_remedy():
    results = run(refund(CALM, 440.01), refund(CALM, 0), refund(CALM), refund(CALM), hold(CALM),
                  refund(NOT_QUALIFIED))
    assert results[:2] == ["invalid_amount"] * 2
    assert results[2]["amount_eur"] == "440.00"
    assert results[3:] == ["remedy_exists", "remedy_exists", "not_qualified"]


def test_anger_needs_no_hand_off():
    refused, done = run(
        ("handoff_to_safety_agent", {"reservation_id": ANGRY, "signals": [], "reason": "Angry"}),
        refund(ANGRY))
    assert refused == "no_signal"
    assert done["status"] == "refunded"


def test_empty_host_message_is_refused():
    assert run(message(CALM, " ")) == ["empty_message"]


def test_start_up_keeps_stdout_clean(capsys):
    run()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("variable", ["LISTINGS_FILE", "TICKETS_FILE"])
def test_server_does_not_start_without_its_files(tmp_path, monkeypatch, variable):
    async def start():
        async with load_data(mcp):
            pass
    monkeypatch.setenv(variable, str(tmp_path / "missing.csv"))
    with pytest.raises(InputError):
        asyncio.run(start())
