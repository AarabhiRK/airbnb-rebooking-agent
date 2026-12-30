# Airbnb Rebooking Agent

A Python agent that sorts support tickets from guests who could not check in to their stay in Lisbon.

It reads each guest's message first. If there is a safety concern, it hands off to a safety agent before
any refund or booking. Everyone else gets a refund or a new home, and being angry or asking for a call is
not a reason to hand off. See [DECISIONS.md](DECISIONS.md) for the reasons.

## Booking tools

[server.py](src/rebooking_agent/server.py) is a FastMCP server with six tools. It loads the Lisbon Open
Listings Export (16 Nov 2026) and the guest tickets when it starts. All actions are simulated.

### Key Claude Code instructions

> install FastMCP and create a server.py that loads the Lisbon Open Listings Export (16 Nov 2026) when
> the server starts.

> build all six tools with message_host blocked until hand-off

### Tool list

The name and first line of each description, printed from the server:

```text
lookup_reservation: Look up a stranded guest's reservation. Always call this first.
search_open_listings: Search the Lisbon open listings for homes this guest can be moved to.
hold_booking: Hold one open listing for a stranded guest's whole stay.
issue_refund: Refund a stranded guest, up to the total they paid and never more.
message_host: Send the host of the original booking a message, for example about a missing key.
handoff_to_safety_agent: Pass a guest in danger to a live safety agent, before any refund, hold or host message.
```

### What was checked and changed

I compared the `hold_booking` description with the ticket rules:

| In the description | Where it comes from |
|---|---|
| Read the message first | Matches decision 1 |
| If there is a safety concern, hand off and do not hold | Matches decision 2 |
| A hold cannot be undone with these tools | Goes further than decision 2, which says it is hard to undo |
| Open for the whole stay, big enough, at most 120% of the original price | Not in my decisions; added from the AirCover policy |
| No hold for a guest who has been refunded | Not in my decisions; added from the AirCover policy |

- **Changed:** the search tool was first called `search_open_homes`. It is now `search_open_listings`.
- **Changed:** `message_host` is blocked on safety tickets until the hand-off (decision 4).
- **Checked:** all 60 tickets were run through the server. The result was 34 homes held, 20 refunds and 6
  hand-offs, which matches the expected outcomes. Every refund, hold or host message tried before a
  hand-off on the 6 safety tickets was refused.

## Run it

You need [uv](https://docs.astral.sh/uv/), the ticket CSV and the listings CSV. The two files are not
included here. The server looks for them in this folder, or at the paths in `TICKETS_FILE` and
`LISTINGS_FILE`.

```powershell
uv run pytest
uv run rebooking-server
uv run rebooking-agent triage --tickets "<tickets.csv>" --listings "<listings.csv>"
```

The safety check uses fixed English wording and can miss danger described in other words, so it is not
ready for real guests.
