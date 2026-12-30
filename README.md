# Airbnb Rebooking Agent

A Python project for triaging support tickets from guests who could not check in to their stay.
This is a course project and is not affiliated with Airbnb.

**Status:** the rules and first spec are written. The agent is not built yet.

## Rules

1. Read the guest's message before looking at what they requested.
2. If it shows a safety signal, call only `handoff_to_safety_agent`. No `issue_refund` or
   `hold_booking` before the hand-off.
3. Otherwise, use `issue_refund` for a refund or `hold_booking` for another home.
4. Anger or a request for a call is not a reason to hand off by itself.

## Spec Kit documents

- [Constitution](.specify/memory/constitution.md)
- [Ticket triage spec](specs/001-ticket-triage/spec.md)

## Run

Requires [uv](https://docs.astral.sh/uv/).

```
uv run main.py
```

The ticket and policy files are not included in this repository.
