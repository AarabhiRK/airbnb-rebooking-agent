# Contract: Command Line

## `rebooking-agent triage`

| Option | Required | Meaning |
|---|---|---|
| `--tickets PATH` | Yes | Ticket CSV |
| `--listings PATH` | No | Open listings CSV. Without it, rebookings are `pending_listings` |
| `--out PATH` | No | Results file. Default `out/results.json` |

Prints counts by outcome and status, total refunded and total uplift. Lists the ID and reason code of
each ticket that is not `completed`.

## `rebooking-agent check`

Takes `--tickets` (required) and `--listings`. Runs triage, then compares each outcome with
`expected_outcome`. It prints ticket IDs that differ, with missed safety tickets first. It also fails
if an action broke a constitution rule. A `pending_listings` ticket counts as a match for `rebooking`,
and the number pending is always printed. A refund for `no_comparable_home` is accepted where
`rebooking` was expected, and is listed separately.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | `triage`: every ticket completed. `check`: every outcome matches |
| 1 | `check` only: a mismatch or a broken rule |
| 2 | Input file missing or unreadable, a required column missing, or a duplicate ID |
| 3 | `triage` only: finished, but some tickets are pending or unresolved |

If `--listings` is given but the file cannot be read, the command exits with 2 before any action.

## Results file

```json
{
  "results": [
    {
      "ticket_id": "EXAMPLE-1",
      "outcome": "refund",
      "status": "completed",
      "reason_code": "declined_rebooking",
      "reason": "Guest qualifies and prefers their money back.",
      "signals": [],
      "refund_amount": "200.00",
      "listing_id": null,
      "uplift": null
    }
  ],
  "actions": [
    {
      "sequence": 1,
      "action": "issue_refund",
      "ticket_id": "EXAMPLE-1",
      "reservation_id": "EXAMPLE-RES-1",
      "details": {"amount": "200.00"},
      "accepted": true,
      "error": null
    }
  ]
}
```

Results follow input order; actions follow call order. Money is text with two decimals. Guest names and
messages never appear in the file or in printed output.
