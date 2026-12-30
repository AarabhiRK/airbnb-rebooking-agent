"""Compares results with the expected outcomes, and checks the action log for broken rules."""

from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class Report:
    matched: int = 0
    mismatches: list[tuple[str, str, str]] = field(default_factory=list)
    no_home_refunds: list[str] = field(default_factory=list)
    pending: int = 0
    broken_rules: list[str] = field(default_factory=list)

    @property
    def missed_safety(self):
        return [item for item in self.mismatches if item[1] == "safety"]


def compare(rows, results, actions, expected):
    report = Report(broken_rules=_broken_rules(rows, results, actions))
    for result in results:
        wanted = expected[result.ticket_id]
        report.pending += result.status == "pending_listings"
        if result.outcome == wanted:
            report.matched += 1
        elif wanted == "rebooking" and result.reason_code == "no_comparable_home":
            report.matched += 1
            report.no_home_refunds.append(result.ticket_id)
        else:
            report.mismatches.append((result.ticket_id, wanted, result.outcome or "none"))
    report.mismatches.sort(key=lambda item: item[1] != "safety")
    return report


def _broken_rules(rows, results, actions):
    paid = {row["ticket_id"]: row["total_paid"] for row in rows}
    safety = {result.ticket_id for result in results if result.outcome == "safety"}
    handed_off, remedied, broken = set(), set(), []
    for call in actions.calls:
        if call.action == "handoff_to_safety_agent":
            handed_off.add(call.ticket_id)
            continue
        if call.ticket_id in safety:
            broken.append(f"{call.ticket_id}: {call.action} was tried on a safety ticket")
        if not call.accepted:
            continue
        if call.ticket_id in remedied:
            broken.append(f"{call.ticket_id}: more than one remedy")
        remedied.add(call.ticket_id)
        if call.action == "issue_refund":
            if Decimal(call.details["amount"]) > Decimal(paid[call.ticket_id]):
                broken.append(f"{call.ticket_id}: refund is above what was paid")
    broken += [f"{ticket}: safety ticket was not handed off" for ticket in safety - handed_off]
    return broken
