# Tasks: Stranded Guest Ticket Triage

**Input**: Design documents from `specs/001-ticket-triage/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Required by constitution principle V. Tests are written before the code they cover.

## Phase 1: Setup

- [X] T001 Set up the package, `rebooking-agent` command, uv_build and pytest in pyproject.toml and src/rebooking_agent/__init__.py; remove main.py
- [X] T002 [P] Add `out/` and test caches to .gitignore

---

## Phase 2: Foundational

- [X] T003 [P] Write builders for invented tickets and listings in tests/factories.py
- [X] T004 [P] Write loader tests in tests/test_loader.py
- [X] T005 [P] Write action guard tests from contracts/actions.md in tests/test_actions.py
- [X] T006 Create the types in src/rebooking_agent/models.py, following data-model.md `TicketMessage.ticket_id`, `TicketMessage.reservation_id`, `TicketMessage.message`, `Result.outcome`, `Result.status`, `Result.reason_code`, `Result.reason`, `Result.signals`, `Result.refund_amount`, `Result.listing_id` and `Result.uplift`
- [X] T007 Read and validate tickets in src/rebooking_agent/loader.py, following data-model.md `Ticket.ticket_id`, `Ticket.reservation_id`, `Ticket.opened_at`, `Ticket.neighborhood`, `Ticket.bedrooms`, `Ticket.party_size`, `Ticket.check_in`, `Ticket.check_out`, `Ticket.nightly_price`, `Ticket.total_paid`, `Ticket.host_cancelled_at`, `Ticket.host_last_reply_at`, `Ticket.requested` and `Ticket.message`
- [X] T008 Implement the three simulated actions, their guards and the call log in src/rebooking_agent/actions.py

**Checkpoint**: Tickets load, and forbidden actions are refused.

---

## Phase 3: User Story 1 - A guest in danger reaches a human (Priority: P1) MVP

**Goal**: Every safety ticket is handed off before anything else happens.

**Independent Test**: Run the safety check on all tickets and compare with the expected safety tickets.

- [X] T009 [P] [US1] Write tests for each signal, with invented rewordings and non-signals, in tests/test_safety.py
- [X] T010 [US1] Write hand-off and ordering tests in tests/test_triage.py
- [X] T011 [US1] Implement `find_signals` in src/rebooking_agent/safety.py
- [X] T012 [US1] Implement pass 1 in src/rebooking_agent/triage.py

**Checkpoint**: Safety tickets are handed off with no refund or hold.

---

## Phase 4: User Story 2 - A guest who wants their money back is refunded (Priority: P2)

**Goal**: Qualifying guests who decline another home are refunded what they paid.

**Independent Test**: Triage refund requests without a safety signal and check the outcome and amount.

- [X] T013 [P] [US2] Write qualification and need tests in tests/test_needs.py
- [X] T014 [US2] Add refund tests to tests/test_triage.py
- [X] T015 [US2] Implement qualification and refund-or-rebooking in src/rebooking_agent/needs.py
- [X] T016 [US2] Add refunds to pass 2 in src/rebooking_agent/triage.py

**Checkpoint**: Refund tickets are complete.

---

## Phase 5: User Story 3 - A guest who needs a home is rebooked (Priority: P3)

**Goal**: A comparable home is held, or the guest is refunded if there is none.

**Independent Test**: Triage rebooking requests against invented listings and check each held home.

- [X] T017 [P] [US3] Write tests for the five comparable-home tests and ordering in tests/test_listings.py
- [X] T018 [US3] Add rebooking tests to tests/test_triage.py
- [X] T019 [US3] Read listings in src/rebooking_agent/loader.py, following data-model.md `Listing.listing_id`, `Listing.neighborhood`, `Listing.bedrooms`, `Listing.max_guests`, `Listing.nightly_price`, `Listing.available_from`, `Listing.available_to` and `Listing.status`
- [X] T020 [US3] Implement comparison and ordering in src/rebooking_agent/listings.py
- [X] T021 [US3] Add holds, uplift and the no-home refund to pass 2 in src/rebooking_agent/triage.py

**Checkpoint**: All three stories work with invented listings.

---

## Phase 6: Polish and Acceptance

- [X] T022 [P] Write command tests in tests/test_cli.py and real-ticket tests in tests/test_real_tickets.py
- [X] T023 Compare outcomes and check the rules in src/rebooking_agent/check.py
- [X] T024 Implement the `triage` and `check` commands in src/rebooking_agent/cli.py
- [X] T025 Update README.md
- [X] T026 Run quickstart.md steps 1 to 3 on the 60 tickets
- [ ] T027 Run quickstart.md step 4 with the real open listings file (blocked: file not supplied)

## Dependencies & Execution Order

Setup, then Foundational, then User Stories 1, 2 and 3 in order, then Polish. The stories share
src/rebooking_agent/triage.py, so their work in that file is sequential.

**Parallel examples**: T003, T004 and T005 together; T009, T013 and T017 together.

## Implementation Strategy

User Story 1 is the MVP: it already gets guests in danger to a human. Refunds come next, then
rebooking, which needs the listings file for real results.
