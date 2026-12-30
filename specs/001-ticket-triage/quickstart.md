# Quickstart: Checking Ticket Triage

These steps work once the feature is implemented. Commands and exit codes are described in
[contracts/cli.md](./contracts/cli.md).

## Prerequisites

- [uv](https://docs.astral.sh/uv/)
- The private ticket CSV in the repository root
- The open listings CSV, for step 4 only

## Setup

```powershell
uv sync
$tickets = "Lisbon Stranded Guest Tickets (16 Nov 2026).csv"
```

## 1. Run the tests

```powershell
uv run pytest
```

Expected: all pass. Tests on the real tickets are skipped if the CSV is absent, so a pass without it is
not enough to accept a rule change.

## 2. Triage without listings

```powershell
uv run rebooking-agent triage --tickets $tickets
```

Expected: exit code 3, because no home can be held yet.

| Outcome | Count | Status |
|---|---|---|
| `safety` | 6 | `completed` |
| `refund` | 20 | `completed` |
| `rebooking` | 34 | `pending_listings` |

In `out/results.json`, the first 6 actions are hand-offs, no safety ticket has a refund or hold, and no
guest name or message appears.

## 3. Compare with expected outcomes

```powershell
uv run rebooking-agent check --tickets $tickets
```

Expected: exit code 0, 60 matches, 0 missed safety tickets, 34 pending. Run this before accepting any
rule change.

## 4. Triage with listings

```powershell
uv run rebooking-agent triage --tickets $tickets --listings <open-listings.csv>
```

Expected: exit code 0 and nothing pending. Each of the 34 rebooking tickets has either a held home or a
full refund with reason `no_comparable_home`. No listing is held twice.
