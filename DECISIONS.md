# How I Decided the Rules

These are the rules I worked out with Zero, the project simulator. My words are quoted. Zero's side is
summarised.

## 1. What comes first, the request or the message?

Zero asked me to pick one real ticket as the example. I picked 0034.

> 0034 asks for refund but is a safety concern, read the message and they need help. So for this, we
> would do `handoff_to_safety_agent`, and for the other ones, we can do `issue_refund` and
> `hold_booking`.

**Rule:** read the message first. Check for safety, then look at the request type.

## 2. What can the agent do before the hand-off?

My first answer was `hold_booking`. Zero pushed back: a hold changes the guest's booking before anyone
has looked at their situation, and it is hard to undo. I changed the rule:

> All the refund ones will go to refund (issue it) but if there was a safety concern, they will not
> issue refund or hold booking and will first handoff to safety agent.

**Rule:** no `issue_refund` and no `hold_booking` until `handoff_to_safety_agent` has happened.

## 3. Does a furious guest, or one who asks for a call, go to a human?

> No, sometimes furious guests ask for a call or somebody who just does not know what to do and how to
> fix the problem, but we can find it through the new booking or refund, so they do not need a call.

**Rule:** being angry or asking for a call is not a reason to hand off. A safety concern in the same
message still is, because safety is always checked first.
