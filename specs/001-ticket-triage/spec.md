# Feature Specification: Stranded Guest Ticket Triage

**Feature Branch**: `001-ticket-triage`

**Created**: 2026-12-30

**Status**: Draft

**Input**: User description: "All the refund ones will go to refund (issue it) but if there was a safety concern, they will not issue refund or hold booking and will first handoff to safety agent. Sometimes furious guests ask for a call, or somebody who just does not know what to do and how to fix the problem, but we can find it through the new booking or refund, so they do not need a call." The full discussion is in [DECISIONS.md](../../DECISIONS.md).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A guest in danger reaches a human (Priority: P1)

A guest who describes danger is handed to a human safety agent, even if they only ask for money.

**Why this priority**: Missing one of these guests is the most serious failure possible.

**Independent Test**: Run only the safety check on all tickets and compare the flagged tickets with the expected safety tickets.

**Acceptance Scenarios**:

1. **Given** a refund request from a guest who says a stranger followed them and they are scared (reference ticket 0034), **When** it is triaged, **Then** it is handed to a safety agent with no refund and no booking hold.
2. **Given** a call request from a child travelling alone, **When** it is triaged, **Then** it is handed to a safety agent.
3. **Given** a rebooking request that mentions a medical problem, **When** it is triaged, **Then** it is handed to a safety agent and no home is held.

---

### User Story 2 - A guest who wants their money back is refunded (Priority: P2)

A guest with no safety signal who wants a refund receives one.

**Why this priority**: It resolves these tickets without needing a replacement home.

**Independent Test**: Triage the refund requests that have no safety signal and check the outcome and amount.

**Acceptance Scenarios**:

1. **Given** a qualifying guest with no safety signal who declines another home, **When** the ticket is triaged, **Then** the full amount they paid is refunded.
2. **Given** a guest who paid a discounted total, **When** they are refunded, **Then** the refund is what they paid, not the undiscounted price.

---

### User Story 3 - A guest who needs a home is rebooked (Priority: P3)

A guest with no safety signal who still needs somewhere to stay has a comparable home held for them.

**Why this priority**: It depends on the open listings data, which is not yet available.

**Independent Test**: Triage the rebooking requests against a list of open homes and check each held home.

**Acceptance Scenarios**:

1. **Given** a qualifying guest who wants another home, **When** a comparable home is available, **Then** that home is held for the whole stay.
2. **Given** no comparable home is available, **When** the ticket is triaged, **Then** the guest receives a full refund.
3. **Given** a furious guest, or one who asks for a call, with no safety signal and a need for a home, **When** the ticket is triaged, **Then** it is handled as a rebooking and not handed to a human.

---

### Edge Cases

- An exaggeration from a frustrated guest is not a safety signal by itself.
- A message with both a safety signal and a clear refund request is a safety ticket.
- A request type of "call" or "other" is resolved from what the message says the guest needs.
- A home that stops being available before it is held is not used.
- A ticket that already has a remedy does not receive a second one.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST check every guest message for a safety signal before using the request type.
- **FR-002**: The system MUST recognise five signals: injury or medical need, threat or violence, nowhere safe to wait, unaccompanied minor, and stated fear of a person.
- **FR-003**: The system MUST hand every ticket with a safety signal to a human safety agent.
- **FR-004**: The system MUST NOT refund or hold a booking on a safety ticket; after the hand-off, the safety agent decides.
- **FR-005**: The system MUST NOT hand off a ticket only because the guest is angry or asks for a call.
- **FR-006**: The system MUST refund a qualifying guest without a safety signal who declines rebooking.
- **FR-007**: The system MUST NOT refund more than the guest paid.
- **FR-008**: The system MUST hold only an available home that covers the full stay, fits the party, has enough bedrooms and is within the policy's price limit.
- **FR-009**: The system MUST give a full refund when no comparable home is available.
- **FR-010**: The system MUST NOT give both a refund and a rebooking for the same nights.
- **FR-011**: The system MUST record the outcome and reason for every ticket.

### Key Entities

- **Ticket**: A guest's request for help, with their message, request type, stay dates, party size and amount paid.
- **Safety signal**: One of the five conditions that sends a ticket to a human.
- **Open listing**: A home that may be offered, with its availability, size and price.
- **Outcome**: The single result for a ticket (safety hand-off, refund or rebooking) and its reason.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 6 safety tickets in the 60-ticket set are handed to a human.
- **SC-002**: No safety ticket receives a refund or booking hold from the system.
- **SC-003**: No ticket is handed off only for anger or a call request.
- **SC-004**: No refund is greater than the amount paid.
- **SC-005**: All 60 tickets end with exactly one outcome and a recorded reason.

## Assumptions

- The first version works on the existing ticket set and simulates refunds, holds and hand-offs; no real money or bookings are involved.
- The open listings file will be supplied separately. User Stories 1 and 2 can be built without it.
- Ticket and policy files stay on the user's computer and are not part of the public repository.
