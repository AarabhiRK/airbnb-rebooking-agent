# Decisions

## 1. Read the message before the request type

The agent checks the message for a safety concern, then looks at what the guest requested. Ticket 0034
shows why: it asks for a refund, but the message shows that the guest needs help.

## 2. Hand off before any refund or booking

If there is a safety concern, the agent calls `handoff_to_safety_agent` first. It does not call
`issue_refund` or `hold_booking` before that. A hold changes the guest's booking before anyone has looked
at their situation, and it is hard to undo.

## 3. Angry guests do not need a call

Being furious, asking for a call or not knowing what to do is not a reason to hand off. A refund or a new
booking can fix the problem. If the same message has a safety concern, the agent still hands off.

## 4. Do not message the host before a safety hand-off

On a safety ticket, `message_host` is blocked until `handoff_to_safety_agent` has happened. The project
kickoff bans only refunds and holds before the hand-off, so this is my own stricter rule. The guest may be
afraid of the host, and a message could make things worse.
