# Implementation Plan: Stranded Guest Ticket Triage

**Branch**: `001-ticket-triage` | **Date**: 2026-12-30 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-ticket-triage/spec.md`

## Summary

A Python command-line program reads the local ticket CSV and gives every ticket one outcome. It works
in two passes. Pass 1 checks every message for the five safety signals and hands matching tickets to a
safety agent. Pass 2 handles the remaining tickets with a refund or a rebooking. The three actions
(`handoff_to_safety_agent`, `issue_refund`, `hold_booking`) are simulated: they enforce the rules and
record the call in memory, and nothing leaves the computer. Decisions use fixed, readable rules, not a
language model ([research R1](./research.md#r1-how-messages-are-read)).

## Technical Context

**Language/Version**: Python 3.13 (from `.python-version`)

**Primary Dependencies**: None at runtime (standard library: `csv`, `re`, `decimal`, `datetime`, `argparse`, `json`)

**Project tooling**: uv for environment, dependencies and running; `uv_build` as the build backend

**Storage**: Local files. Input: ticket CSV and, when supplied, open listings CSV. Output: one JSON results file

**Testing**: pytest, as a uv development dependency

**Target Platform**: Local command line (developed on Windows; no platform-specific code)

**Project Type**: Single project, command-line program

**Performance Goals**: 60 tickets against 450 listings in under 5 seconds

**Constraints**: Works offline; no guest message is sent anywhere; money uses `Decimal`; no guest name or message in results or logs

**Scale/Scope**: One incident: 60 tickets, 450 listings, English messages

**Open dependency**: The open listings file has not been supplied. Its column names are known from the
policy, so User Story 3 can be built and tested with made-up listings, but no real home can be held
until the file arrives ([research R5](./research.md#r5-missing-listings-file)).

## Constitution Check

*GATE: checked before Phase 0 and again after Phase 1. Both passed, with no violations to justify.*

| Principle | How the design meets it | Result |
|---|---|---|
| I. Safety is checked first | Pass 1 covers every ticket before pass 2 starts. `find_signals` receives only the message, so it cannot see the request type | Pass |
| II. No money or booking moves before the hand-off | Pass 2 never receives safety tickets. The simulated actions also reject a refund or hold on a handed-off reservation | Pass |
| III. Hand off for danger, not for tone | Only the five signals cause a hand-off. Anger and call requests have no rule that leads to one | Pass |
| IV. One remedy, within policy | The action layer rejects a second remedy and any refund above `total_paid`. A home must pass all five tests, and its status is checked again at the hold | Pass |
| V. Tested against real tickets | Each rule has pytest tests. `check` compares the full set with expected outcomes and fails on any mismatch or if the file is missing | Pass |
| Data and privacy | Tests use invented messages. Results leave out names and messages. `expected_outcome` is read only by `check`, never by triage | Pass |
| Workflow | Python managed with uv; Spec Kit order followed | Pass |

## Project Structure

### Documentation (this feature)

```text
specs/001-ticket-triage/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── actions.md       # The three simulated actions
│   ├── cli.md           # Commands, results file, exit codes
│   └── input-files.md   # CSV columns
└── tasks.md             # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
src/rebooking_agent/
├── __init__.py
├── models.py      # Ticket, Listing, Result and related types
├── loader.py      # Reads the CSVs; does not expose expected_outcome
├── safety.py      # find_signals(message)
├── needs.py       # Qualification, and refund or rebooking
├── listings.py    # Comparable-home tests and ordering
├── actions.py     # The three simulated actions and their guards
├── triage.py      # The two passes
├── check.py       # Compares results with expected outcomes
└── cli.py         # `triage` and `check` commands

tests/
├── factories.py   # Builds invented tickets and listings in code
├── test_loader.py
├── test_safety.py
├── test_needs.py
├── test_listings.py
├── test_actions.py
├── test_triage.py
├── test_cli.py
└── test_real_tickets.py   # Skipped if the private CSV is absent
```

**Structure Decision**: One package with one module per rule area. `pyproject.toml` gains a build
backend, a `rebooking-agent` command and a pytest development dependency. The placeholder `main.py` is
removed and the README run command updated. `out/` is added to `.gitignore`. Test data is built in code
because `.gitignore` excludes all CSV files.

## Delivery Order

1. **Setup and shared parts**: package, models, ticket loader, actions with guards.
2. **User Story 1**: safety check and hand-off pass. Usable alone.
3. **User Story 2**: qualification, need detection, refunds.
4. **User Story 3**: comparable homes and holds, tested with invented listings.
5. **Acceptance**: `check` on the 60 tickets, then again once the listings file arrives.

## Known Limits

- **Wording**: rules can miss danger described in words they do not cover. Passing on 60 known tickets
  does not prove they work on new ones, so tests must include invented rewordings of each signal.
- **Language**: only English is covered. All 60 messages are in English, even where `guest_language` is not.
- These rules must not be used on live guests without solving both.

## Complexity Tracking

No constitution violations.
