# Research: Stranded Guest Ticket Triage

Findings come from the spec, the constitution, the local policy document and a check of the 60 tickets.

## R1. How messages are read

- **Decision**: Use fixed word and phrase rules, grouped by signal, in `safety.py` and `needs.py`.
- **Rationale**: They work offline, keep guest messages on the computer, give the same answer every
  time and can name the signal that matched. A rough prototype matched all 60 expected outcomes and
  found all 6 safety tickets with no false hand-offs. It was written after seeing those tickets, so this
  shows the approach is workable, not that it will do as well on new messages.
- **Alternatives considered**: A language model would handle new wording and other languages better, but
  sends guest messages to an outside service, needs a key, and can vary between runs. `find_signals` is
  a single function, so one could replace it later. A trained classifier was rejected: 6 safety examples
  are too few.

## R2. When a safety rule is unsure

- **Decision**: Prefer a hand-off. Negated wording such as "nobody is hurt" may still cause one. Common
  figures of speech are not listed as signals. General distress, anger, luggage or waiting do not count.
- **Rationale**: A missed guest is the worst failure; an extra hand-off costs a little agent time.
- **Alternatives considered**: Handling negation was rejected because a mistake there hides real danger.

## R3. Order of work

- **Decision**: Two passes. Check safety on every ticket and hand off first, then handle the rest in
  `opened_at` order. Pass 1 needs only the ticket ID, reservation ID and message.
- **Rationale**: No guest in danger waits behind a refund. A bad date or price in a row cannot stop its
  hand-off.
- **Alternatives considered**: One pass per ticket is simpler, but a late safety ticket would wait.

## R4. Refund or rebooking

- **Decision**: Apply in order:
  1. The message clearly asks for only one of the two: use that.
  2. Otherwise, use `guest_requested` if it is `refund` or `rebooking`.
  3. Otherwise (`callback` or `other`), choose rebooking.
- **Rationale**: The message comes before the request type. When a guest is undecided, a hold still
  leaves a refund possible, while a refund closes the stay. The expected outcomes agree.
- **Alternatives considered**: Using the request type first contradicts the feature description.

## R5. Missing listings file

- **Decision**: Without a listings file, a rebooking ticket gets the outcome `rebooking` with status
  `pending_listings`. No hold and no refund is made, and the command exits with code 3.
- **Rationale**: "We have no list" is not "no comparable home exists". Treating them as the same would
  wrongly refund all 34 guests who want a home.
- **Alternatives considered**: Inventing listings for real tickets was rejected because it would report
  homes that do not exist. Invented listings are used only in tests.

## R6. Choosing between comparable homes

- **Decision**: Apply the five policy tests, then prefer the same `neighborhood`, then the lowest
  `nightly_price`, then the lowest `listing_id`. If a hold fails, try the next home. If none is left,
  refund in full.
- **Rationale**: The policy prefers the same or a neighbouring area but gives no list of neighbours, so
  only an exact match is used. The final rule makes results repeatable.
- **Alternatives considered**: Reading preferred areas or extras (lift, cot, parking) from messages is
  outside the spec.

## R7. Uplift budget

- **Decision**: Report total uplift; do not add budget-limiting logic.
- **Rationale**: Even if all 34 expected rebookings cost the full 120%, uplift would be EUR 6,327.30,
  below the EUR 9,000 budget. The limit cannot be reached with this ticket set.
- **Alternatives considered**: Enforcing the budget needs a rule for what happens when it runs out, and
  the policy has none. Revisit this if the ticket set changes.

## R8. Who qualifies

- **Decision**: A guest qualifies if any one of these is true:
  - `host_cancelled_at` is on the check-in date or up to 30 days before it.
  - The message describes no working access.
  - The message says the host is not answering, and `host_last_reply_at` is empty or no later than `opened_at`.

  A ticket with no signal that does not qualify gets status `unresolved`, reason `not_qualified`, no
  action, and exit code 3.
- **Rationale**: The first two follow the policy. An old last reply alone proves little, so the message
  must support it. The spec gives no outcome for guests who do not qualify; reporting them is safer than
  paying or handing off. In this set, 56 tickets have a same-day cancellation; the other 4 depend on the
  message rules.
- **Alternatives considered**: Treating everyone as qualifying would ignore the word "qualifying" in FR-006.

## R9. Refund amount

- **Decision**: Refund exactly `total_paid`, as `Decimal`.
- **Rationale**: One ticket's total is lower than nightly price times nights, so recalculating would
  overpay. The spec has no case for a partial refund.
- **Alternatives considered**: `float` was rejected because it can misplace cents at the price limit.

## R10. Simulated actions

- **Decision**: One in-memory `Actions` object holds the call log and listing statuses for a run, and
  checks the rules itself. Each run starts fresh.
- **Rationale**: Even if triage has a bug, a forbidden call is refused. Tests can inspect the log.
- **Alternatives considered**: Plain logging functions would not enforce the rules. Saving state between
  runs is not needed for a simulation.

## R11. Tooling

- **Decision**: uv with a `src` layout and `uv_build`; pytest as a development dependency; no runtime dependencies.
- **Rationale**: The user asked for Python, uv and pytest. The standard library covers the rest.
- **Alternatives considered**: pandas and pydantic add little for 60 rows.
