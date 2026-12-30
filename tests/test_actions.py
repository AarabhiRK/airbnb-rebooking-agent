from datetime import date
from decimal import Decimal

import pytest
from factories import listing

from rebooking_agent.actions import ActionRefused, Actions
from rebooking_agent.models import SafetySignal

SIGNALS = [SafetySignal.THREAT]
STAY = (date(2026, 11, 16), date(2026, 11, 20))


def refund(actions, amount="100.00"):
    actions.issue_refund("T", "R", Decimal(amount), Decimal("100.00"), "test")


def hold(actions, listing_id="LST-100001", reservation="R", stay=STAY):
    actions.hold_booking("T", reservation, listing_id, *stay)


def refused(code, call, *args, **kwargs):
    with pytest.raises(ActionRefused) as error:
        call(*args, **kwargs)
    assert error.value.code == code


def test_no_refund_or_hold_after_hand_off():
    actions = Actions([listing()])
    actions.handoff_to_safety_agent("T", "R", SIGNALS, "test")
    refused("handed_off", refund, actions)
    refused("handed_off", hold, actions)
    assert [call.accepted for call in actions.calls] == [True, False, False]
    assert actions.listings["LST-100001"].status == "available"


def test_hand_off_needs_a_signal_and_happens_once():
    actions = Actions()
    refused("no_signal", actions.handoff_to_safety_agent, "T", "R", [], "test")
    actions.handoff_to_safety_agent("T", "R", SIGNALS, "test")
    refused("already_handed_off", actions.handoff_to_safety_agent, "T", "R", SIGNALS, "test")


@pytest.mark.parametrize("amount", ["100.01", "0.00", "-5.00"])
def test_refund_must_be_within_what_was_paid(amount):
    refused("invalid_amount", refund, Actions(), amount)


def test_only_one_remedy():
    actions = Actions([listing()])
    refund(actions)
    refused("remedy_exists", hold, actions)
    refused("remedy_exists", refund, actions)
    actions = Actions([listing()])
    hold(actions)
    refused("remedy_exists", refund, actions)


def test_hold_guards():
    actions = Actions([listing(1), listing(2)])
    refused("unknown_listing", hold, actions, "LST-100009")
    refused("dates_not_covered", hold, actions, stay=(STAY[0], date(2026, 11, 21)))
    hold(actions)
    assert actions.listings["LST-100001"].status == "on_hold"
    refused("not_available", hold, actions, reservation="R2")
