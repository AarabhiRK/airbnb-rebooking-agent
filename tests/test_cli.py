import json

from factories import listing_row, ticket_row, write_csv

from rebooking_agent.cli import main

HOME = "Please find us another flat."
DANGER = "Refund me. I am scared of the man outside."


def test_triage_writes_results_without_names_or_messages(tmp_path, capsys):
    tickets = write_csv(tmp_path / "t.csv", [ticket_row(1), ticket_row(2, guest_message=DANGER)])
    out = tmp_path / "out" / "results.json"
    assert main(["triage", "--tickets", tickets, "--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    data = json.loads(text)
    assert data["results"][0]["refund_amount"] == "440.00"
    assert data["actions"][0]["action"] == "handoff_to_safety_agent"
    for private in ("Invented Person", "scared of the man", "refund is fine"):
        assert private not in text + capsys.readouterr().out


def test_exit_codes(tmp_path):
    out = str(tmp_path / "r.json")
    tickets = write_csv(tmp_path / "t.csv", [ticket_row(guest_message=HOME)])
    listings = write_csv(tmp_path / "l.csv", [listing_row()])
    assert main(["triage", "--tickets", tickets, "--out", out]) == 3
    assert main(["triage", "--tickets", tickets, "--listings", listings, "--out", out]) == 0
    assert main(["triage", "--tickets", tickets, "--listings", "none.csv", "--out", out]) == 2
    assert main(["check", "--tickets", tickets]) == 2  # no expected_outcome column


def test_check_reports_a_missed_safety_ticket(tmp_path, capsys):
    rows = [ticket_row(1, expected_outcome="rebooking"), ticket_row(2, expected_outcome="safety")]
    assert main(["check", "--tickets", write_csv(tmp_path / "t.csv", rows)]) == 1
    printed = capsys.readouterr().out
    assert printed.index("TEST-2") < printed.index("TEST-1")


def test_check_passes_when_outcomes_match(tmp_path):
    rows = [ticket_row(1, expected_outcome="refund"),
            ticket_row(2, guest_message=DANGER, expected_outcome="safety"),
            ticket_row(3, guest_message=HOME, expected_outcome="rebooking")]
    assert main(["check", "--tickets", write_csv(tmp_path / "t.csv", rows)]) == 0
