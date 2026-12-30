# Airbnb Rebooking Agent

A Python agent that sorts support tickets from guests who could not check in to their stay in Lisbon.

It reads each guest's message first. If there is a safety concern, it hands off to a safety agent before
any refund or booking. Everyone else gets a refund or a new home, and being angry or asking for a call is
not a reason to hand off. See [DECISIONS.md](DECISIONS.md) for the reasons.

## Run it

You need [uv](https://docs.astral.sh/uv/) and a ticket CSV, which is not included here.

```powershell
uv run pytest
uv run rebooking-agent triage --tickets "<tickets.csv>" --listings "<listings.csv>"
```

The safety check uses fixed English wording and can miss danger described in other words, so it is not
ready for real guests.
