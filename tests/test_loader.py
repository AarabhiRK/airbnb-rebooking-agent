import pytest
from factories import listing_row, ticket_row, write_csv

from rebooking_agent.loader import (
    InputError, RowError, load_listings, load_ticket_rows, parse_ticket,
)


def test_triage_rows_never_contain_expected_outcome_or_name(tmp_path):
    path = write_csv(tmp_path / "t.csv", [ticket_row(expected_outcome="refund")])
    row = load_ticket_rows(path)[0]
    assert "expected_outcome" not in row
    assert "guest_name" not in row


def test_duplicate_id_stops_the_run(tmp_path):
    path = write_csv(tmp_path / "t.csv", [ticket_row(1), ticket_row(2, ticket_id="TEST-1")])
    with pytest.raises(InputError):
        load_ticket_rows(path)


def test_missing_file_and_missing_column(tmp_path):
    with pytest.raises(InputError):
        load_ticket_rows(str(tmp_path / "none.csv"))
    row = ticket_row()
    del row["total_paid"]
    with pytest.raises(InputError):
        load_ticket_rows(write_csv(tmp_path / "t.csv", [row]))


@pytest.mark.parametrize("change", [
    {"check_out_date": "2026-11-16"},
    {"total_paid": "0"},
    {"total_paid": "NaN"},
    {"party_size": "0"},
    {"bedrooms": "-1"},
    {"opened_at": "2026-11-16T14:00:00"},
    {"guest_requested": "voucher"},
    {"guest_message": "  "},
])
def test_bad_values_are_rejected(change):
    with pytest.raises(RowError):
        parse_ticket(ticket_row(**change))


def test_bad_listing_is_skipped_and_reported(tmp_path):
    rows = [listing_row(1), listing_row(2, status="maybe")]
    listings, skipped = load_listings(write_csv(tmp_path / "l.csv", rows))
    assert [item.listing_id for item in listings] == ["LST-100001"]
    assert skipped == ["LST-100002"]
