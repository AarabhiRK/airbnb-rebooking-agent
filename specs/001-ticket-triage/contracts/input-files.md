# Contract: Input Files

Both files are UTF-8 CSV with a header row. A byte-order mark is accepted, and extra columns are ignored.
Neither file is committed to the repository.

## Tickets

| Use | Columns |
|---|---|
| Safety check | `ticket_id`, `reservation_id`, `guest_message` |
| Other decisions | `opened_at`, `neighborhood`, `bedrooms`, `party_size`, `check_in_date`, `check_out_date`, `nightly_price`, `total_paid`, `host_cancelled_at`, `host_last_reply_at`, `guest_requested` |
| `check` only | `expected_outcome` (`safety`, `refund`, `rebooking`) |

- `triage` works without `expected_outcome` and never reads it.
- Dates are `YYYY-MM-DD`. Times are ISO 8601 with a timezone. Prices are in euros.
- `ticket_id` and `reservation_id` must be unique. A duplicate stops the run before any action.
- A bad value affects only its own row, and only after the safety check on that row.

## Open listings (not yet supplied)

Columns, as named in the policy: `listing_id`, `neighborhood`, `bedrooms`, `max_guests`,
`nightly_price`, `available_from`, `available_to`, `status`.

A row with a bad value is skipped and reported by listing ID. Check these column names against the real
file when it arrives.
