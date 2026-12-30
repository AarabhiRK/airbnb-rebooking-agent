"""The `triage` and `check` commands."""

import argparse
import json
import sys
from collections import Counter
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

from .check import compare
from .loader import InputError, load_expected, load_listings, load_ticket_rows
from .triage import run


def main(argv=None):
    args = _parser().parse_args(argv)
    try:
        rows = load_ticket_rows(args.tickets)
        expected = load_expected(args.tickets) if args.command == "check" else None
        listings, skipped = load_listings(args.listings) if args.listings else (None, [])
        if skipped:
            print(f"Skipped listings with bad values: {', '.join(skipped)}")
        results, actions = run(rows, listings)
        if args.command == "check":
            return _check(rows, results, actions, expected)
        return _triage(results, actions, Path(args.out))
    except InputError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


def _parser():
    parser = argparse.ArgumentParser(prog="rebooking-agent", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    triage = commands.add_parser("triage", help="give every ticket an outcome")
    check = commands.add_parser("check", help="compare outcomes with the expected ones")
    for command in (triage, check):
        command.add_argument("--tickets", required=True, help="ticket CSV")
        command.add_argument("--listings", help="open listings CSV")
    triage.add_argument("--out", default="out/results.json", help="results file")
    return parser


def _triage(results, actions, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    data = {"results": [asdict(result) for result in results],
            "actions": [asdict(call) for call in actions.calls]}
    out.write_text(json.dumps(data, indent=2, default=_money) + "\n", encoding="utf-8")

    for (outcome, status), count in sorted(
            Counter((result.outcome or "none", result.status) for result in results).items()):
        print(f"{outcome:<10} {status:<17} {count}")
    print(f"Total refunded: EUR {_money(sum((r.refund_amount or 0 for r in results), Decimal(0)))}")
    print(f"Total uplift:   EUR {_money(sum((r.uplift or 0 for r in results), Decimal(0)))}")
    unfinished = [result for result in results if result.status != "completed"]
    for result in unfinished:
        print(f"{result.ticket_id}: {result.reason_code}")
    print(f"Results saved to {out}")
    return 3 if unfinished else 0


def _check(rows, results, actions, expected):
    report = compare(rows, results, actions, expected)
    print(f"Matched: {report.matched} of {len(results)}")
    print(f"Missed safety tickets: {len(report.missed_safety)}")
    print(f"Waiting for listings: {report.pending}")
    for ticket_id, wanted, got in report.mismatches:
        print(f"MISMATCH {ticket_id}: expected {wanted}, got {got}")
    for ticket_id in report.no_home_refunds:
        print(f"{ticket_id}: refunded because no comparable home was available")
    for problem in report.broken_rules:
        print(f"RULE BROKEN {problem}")
    return 1 if report.mismatches or report.broken_rules else 0


def _money(value):
    return f"{value:.2f}"
