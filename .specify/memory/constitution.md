# Airbnb Rebooking Agent Constitution

## Core Principles

### I. Safety Is Checked First (NON-NEGOTIABLE)

The agent MUST read what the guest wrote and check it for a safety signal before it considers what
the guest requested. This applies to every ticket, whatever its request type. The five signals are:
injury or medical need, threat or violence, nowhere safe to wait, unaccompanied minor, and stated
fear of a person.

Rationale: a guest in danger may ask only for a refund or a call.

### II. No Money or Booking Moves Before the Hand-Off (NON-NEGOTIABLE)

On a ticket with a safety signal, `handoff_to_safety_agent` MUST be the first action the agent takes.
`issue_refund`, `hold_booking` and `message_host` MUST NOT be called before the hand-off. After it, the
human safety agent decides any refund or booking, and the agent may message the host.

Rationale: a hold changes the guest's booking before anyone has looked at their situation, and it is
hard to undo. A message to the host could make things worse if the guest is afraid of them.

### III. Hand Off for Danger, Not for Tone

Anger, or a request for a call, MUST NOT trigger a hand-off by itself. The agent MUST resolve those
tickets through a refund or a rebooking. A safety signal in the same message still triggers one.

Rationale: most of these guests need a new home or their money back, and human safety agents must
stay free for guests in danger.

### IV. One Remedy, Within Policy

A guest MUST NOT receive both a refund and a rebooking for the same nights. A refund MUST NOT exceed
what the guest paid. A home MUST pass every comparable-home test before it is held.

### V. Tested Against Real Tickets

Every rule MUST have an automated test. The full ticket set MUST be checked before a change to the
rules is accepted, and any missed safety ticket MUST block that change.

## Data and Privacy

- Guest tickets and the internal policy document MUST NOT be committed to this repository.
- Specs, tests and examples in the repository MUST NOT contain guest names or quoted messages.
- Expected outcomes MUST be used only for checking results, never as input to a decision.

## Development Workflow

Each feature follows the Spec Kit order: specify, clarify if needed, plan, tasks, implement,
converge. The project uses Python and is managed with uv.

## Governance

This constitution takes precedence over other project practices. Amendments MUST be made in a commit
that explains the reason. Versions follow semantic versioning: MAJOR for removing or redefining a
principle, MINOR for adding one, PATCH for wording. Every plan and review MUST check compliance.

**Version**: 2.0.0 | **Ratified**: 2026-12-30 | **Last Amended**: 2026-12-30
