from decimal import Decimal

from factories import listing, ticket_row

from rebooking_agent.triage import run

DANGER = "Just refund me. Someone is following us."
HOME = "Please find us another flat."


def accepted(actions):
    return [call.action for call in actions.calls if call.accepted]


def test_danger_with_refund_request_is_only_handed_off():
    results, actions = run([ticket_row(guest_message=DANGER)], [listing()])
    assert results[0].outcome == "safety"
    assert [call.action for call in actions.calls] == ["handoff_to_safety_agent"]


def test_all_hand_offs_come_before_any_money_moves():
    rows = [ticket_row(1), ticket_row(2, guest_message=HOME), ticket_row(3, guest_message=DANGER)]
    results, actions = run(rows, [listing()])
    assert accepted(actions) == ["handoff_to_safety_agent", "issue_refund", "hold_booking"]
    assert [result.outcome for result in results] == ["refund", "rebooking", "safety"]


def test_bad_price_does_not_stop_a_hand_off():
    results, _ = run([ticket_row(guest_message=DANGER, total_paid="oops")], None)
    assert results[0].outcome == "safety"


def test_refund_is_what_the_guest_paid():
    results, _ = run([ticket_row(total_paid="400.00")], None)
    assert results[0].refund_amount == Decimal("400.00")


def test_furious_call_request_is_rebooked():
    row = ticket_row(guest_requested="callback",
                     guest_message="Call me now! I am furious. We need another flat.")
    results, actions = run([row], [listing()])
    assert results[0].reason_code == "home_held"
    assert results[0].listing_id == "LST-100001"
    assert results[0].uplift == Decimal("40.00")
    assert accepted(actions) == ["hold_booking"]


def test_cheaper_home_has_no_uplift():
    results, _ = run([ticket_row(guest_message=HOME)], [listing(nightly_price="90.00")])
    assert results[0].uplift == 0


def test_home_is_held_once_and_earliest_ticket_goes_first():
    rows = [ticket_row(2, guest_message=HOME), ticket_row(1, guest_message=HOME)]
    results, _ = run(rows, [listing()])
    assert [result.reason_code for result in results] == ["no_comparable_home", "home_held"]
    assert results[0].refund_amount == Decimal("440.00")


def test_missing_listings_is_pending_not_refunded():
    results, actions = run([ticket_row(guest_message=HOME)], None)
    assert results[0].status == "pending_listings"
    assert actions.calls == []


def test_unresolved_tickets_get_no_action():
    rows = [ticket_row(1, host_cancelled_at=""), ticket_row(2, total_paid="oops"),
            ticket_row(3, guest_message="")]
    results, actions = run(rows, None)
    assert [result.reason_code for result in results] == [
        "not_qualified", "invalid_ticket", "invalid_ticket"]
    assert actions.calls == []
