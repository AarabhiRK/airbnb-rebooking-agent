# Airbnb Rebooking Agent

A Python agent that sorts support tickets from guests who could not check in to their stay in Lisbon.
This is a simulated course project. It is not affiliated with Airbnb, and no real money or bookings
move.

## My rules

1. **Read the message before the request type.** Ticket 0034 asks for a refund but is a safety concern.
   You only see that they need help if you read the message.
2. **If there is a safety concern, hand off first.** The agent calls `handoff_to_safety_agent`. It does
   not issue a refund or hold a booking before that.
3. **All the other refund ones get a refund.** The agent calls `issue_refund`, never for more than the
   guest paid.
4. **Guests who need a place get a new booking.** The agent calls `hold_booking` on a comparable home.
   If there is none, they get a refund.
5. **Furious guests do not need a call.** Neither does somebody who just does not know what to do. We
   can fix the problem through the new booking or refund.

[DECISIONS.md](DECISIONS.md) shows how I got to these rules, including the one I changed.

## Results on the 60 tickets

| Outcome | Tickets |
|---|---|
| Handed to a safety agent | 6 |
| Refunded | 20 |
| Need a new home (waiting for the open listings file) | 34 |

All 60 match the expected outcomes, and no safety ticket was missed.

## Run it

You need [uv](https://docs.astral.sh/uv/). Put the ticket CSV in this folder, then run:

```powershell
uv run pytest
uv run rebooking-agent check --tickets "Lisbon Stranded Guest Tickets (16 Nov 2026).csv"
uv run rebooking-agent triage --tickets "Lisbon Stranded Guest Tickets (16 Nov 2026).csv"
```

Add `--listings <file>` to hold homes. Without it, `triage` ends with exit code 3 because 34 tickets
are still waiting. The ticket and policy files are not in the GitHub repository.

## Limits

- **Safety wording:** the agent uses fixed English word rules written after seeing the 60 tickets. The
  first version missed all 14 newly invented danger messages, so I added more wording. It can still
  miss danger described in other words, so it is not ready for real guests.
- **Listings:** the open listings file was not supplied. Holding homes was tested only with made-up
  listings.

## Spec Kit documents

- [Constitution](.specify/memory/constitution.md)
- [Spec](specs/001-ticket-triage/spec.md)
- [Plan](specs/001-ticket-triage/plan.md)
- [Tasks](specs/001-ticket-triage/tasks.md)
