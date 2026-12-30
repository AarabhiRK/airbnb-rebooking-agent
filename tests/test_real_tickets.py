"""Checks the supplied 60 tickets. Skipped when the ticket file is not in the project folder."""

from collections import Counter
from pathlib import Path

import pytest

from rebooking_agent.check import compare
from rebooking_agent.loader import load_expected, load_ticket_rows
from rebooking_agent.triage import run

FILES = list(Path(__file__).parents[1].glob("*Stranded Guest Tickets*.csv"))
pytestmark = pytest.mark.skipif(not FILES, reason="ticket file not supplied")


def test_all_60_tickets_match_and_no_rule_is_broken():
    path = str(FILES[0])
    rows = load_ticket_rows(path)
    results, actions = run(rows, None)
    report = compare(rows, results, actions, load_expected(path))
    assert len(results) == 60
    assert report.mismatches == []
    assert report.broken_rules == []
    assert Counter(result.outcome for result in results) == {
        "safety": 6, "refund": 20, "rebooking": 34}
