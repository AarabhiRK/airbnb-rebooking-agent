# Data Model: Stranded Guest Ticket Triage

Column details are in [contracts/input-files.md](./contracts/input-files.md).

## TicketMessage (pass 1)

The minimum needed for the safety check.

| Field | Type | Rule |
|---|---|---|
| `ticket_id` | text | Required, unique |
| `reservation_id` | text | Required |
| `message` | text | Required, not blank |

## Ticket (pass 2)

| Field | Type | Rule |
|---|---|---|
| `ticket_id`, `reservation_id` | text | As above |
| `opened_at` | date-time with timezone | Required |
| `neighborhood` | text | Required |
| `bedrooms` | whole number | 0 or more (0 is a studio) |
| `party_size` | whole number | 1 or more |
| `check_in`, `check_out` | date | `check_out` after `check_in` |
| `nightly_price`, `total_paid` | Decimal | Above 0 |
| `host_cancelled_at`, `host_last_reply_at` | date-time or none | Blank means none |
| `requested` | `refund`, `rebooking`, `callback`, `other` | Required |
| `message` | text | Not blank |

Guest name and `expected_outcome` are deliberately not fields.

## SafetySignal

`injury_or_medical_need`, `threat_or_violence`, `nowhere_safe_to_wait`, `unaccompanied_minor`,
`stated_fear_of_person`. A ticket may have several.

## Listing

| Field | Type | Rule |
|---|---|---|
| `listing_id` | text | `LST-100001` to `LST-100450` |
| `neighborhood` | text | Required |
| `bedrooms`, `max_guests` | whole number | 0 or more; 1 or more |
| `nightly_price` | Decimal | Above 0 |
| `available_from`, `available_to` | date | `available_to` not before `available_from` |
| `status` | `available`, `on_hold`, `booked` | A successful hold changes `available` to `on_hold` |

A listing is **comparable** when all are true:

- `available_from` ≤ `check_in` and `available_to` ≥ `check_out`
- `max_guests` ≥ `party_size`
- listing `bedrooms` ≥ ticket `bedrooms`
- `status` is `available`
- listing `nightly_price` ≤ 1.20 × ticket `nightly_price`

## Result

One per input row.

| Field | Type | Rule |
|---|---|---|
| `ticket_id` | text | From the row |
| `outcome` | `safety`, `refund`, `rebooking` or none | None only when `unresolved` |
| `status` | `completed`, `pending_listings`, `unresolved` | See below |
| `reason_code` | text | See below |
| `reason` | text | Always present; never quotes the message |
| `signals` | list of SafetySignal | Not empty only for `safety` |
| `refund_amount` | Decimal or none | Only for `refund` |
| `listing_id` | text or none | Only for a completed `rebooking` |
| `uplift` | Decimal or none | Completed `rebooking`: max(0, new − original nightly price) × nights |

| `reason_code` | Outcome | Status |
|---|---|---|
| `safety_signal` | `safety` | `completed` |
| `declined_rebooking` | `refund` | `completed` |
| `no_comparable_home` | `refund` | `completed` |
| `home_held` | `rebooking` | `completed` |
| `listings_not_supplied` | `rebooking` | `pending_listings` |
| `not_qualified` | none | `unresolved` |
| `invalid_ticket` | none | `unresolved` |

## Ticket flow

```text
read row
 ├─ ID or message missing ───────────────→ unresolved (invalid_ticket)
 ├─ safety signal found ─────────────────→ hand-off → safety
 └─ no signal
     ├─ another field invalid ───────────→ unresolved (invalid_ticket)
     ├─ does not qualify ────────────────→ unresolved (not_qualified)
     ├─ wants a refund ──────────────────→ refund (declined_rebooking)
     └─ wants a home
         ├─ no listings file ────────────→ rebooking (pending_listings)
         ├─ a comparable home is held ───→ rebooking (home_held)
         └─ no comparable home left ─────→ refund (no_comparable_home)
```

## ActionCall

One log entry per attempted action: `sequence`, `action`, `ticket_id`, `reservation_id`, `details`,
`accepted`, `error`. Rules are in [contracts/actions.md](./contracts/actions.md).
