# Contract: Simulated Actions

All four actions run in memory. Every attempt is logged, including refused ones. A refused action
changes nothing and returns an error code.

## `handoff_to_safety_agent(ticket_id, reservation_id, signals, reason)`

| Refused when | Error |
|---|---|
| `signals` is empty | `no_signal` |
| The reservation was already handed off | `already_handed_off` |

After it succeeds, refunds and holds for that reservation are refused for the rest of the run.

## `issue_refund(ticket_id, reservation_id, amount, total_paid, reason)`

| Refused when | Error |
|---|---|
| The reservation was handed off | `handed_off` |
| The reservation already has a refund or a hold | `remedy_exists` |
| `amount` is below 0.01 or above `total_paid` | `invalid_amount` |

## `hold_booking(ticket_id, reservation_id, listing_id, check_in, check_out)`

| Refused when | Error |
|---|---|
| The reservation was handed off | `handed_off` |
| The reservation already has a refund or a hold | `remedy_exists` |
| The listing ID is unknown | `unknown_listing` |
| The listing is not `available` at that moment | `not_available` |
| The listing does not cover the full stay | `dates_not_covered` |

Success changes the listing to `on_hold`.

## `message_host(ticket_id, reservation_id, message)`

| Refused when | Error |
|---|---|
| The message is empty | `empty_message` |

It is allowed after a hand-off, and it does not count as a remedy.

## Extra checks used by the MCP server

| Refused when | Error | Applies to |
|---|---|---|
| The guest's message shows a safety signal and there was no hand-off yet | `handoff_first` | Refund, hold, host message |
| The guest does not meet a qualifying condition | `not_qualified` | Refund, hold |
| The home fails a comparable-home test | `not_comparable` | Hold |

## What the caller does with a refusal

- `not_available`: try the next comparable home, then refund in full if none is left.
- Any other error is a programming fault. Stop the run with an error; do not try another remedy.
