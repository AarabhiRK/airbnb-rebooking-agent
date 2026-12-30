"""Decides whether a guest qualifies, and whether they want a refund or another home."""

import re

from .safety import normalise

_NO_ACCESS = re.compile(
    r"\b(?:lockbox|key ?box)\b[^.!?]{0,40}\bempty\b|\bempty (?:lockbox|key ?box)\b"
    r"|\bcode\b[^.!?]{0,40}\b(?:wrong|not work|doesn't work|invalid)"
    r"|\b(?:nobody|no one)\b[^.!?]{0,20}\b(?:here|there|at the door|to let us in)\b"
    r"|\b(?:no|without) (?:a )?keys?\b|\blocked out\b"
)
_HOST_SILENT = re.compile(
    r"\bhost\b[^.!?]{0,30}\b(?:not (?:answer|repl|respond)|never (?:answer|repl|respond)"
    r"|isn't (?:answer|repl|respond)|unreachable|switched off)"
)
_HOME = r"(?:place|flat|apartment|studio|room|home|house|two-bed|one-bed|host)"
_NEGATED_HOME = re.compile(
    rf"\b(?:not|don't|no need)\b[^.!?;,]{{0,25}}\b(?:another|new|rebook\w*)\b(?: {_HOME})?")
_NEGATED_REFUND = re.compile(r"\b(?:not|don't)\b[^.!?;,]{0,20}\b(?:refund|money back)\b")
_REFUND = re.compile(r"\brefund|\bmoney back\b|\bback the money\b|\bsend the money\b")
_REBOOK = re.compile(
    rf"\banother\b[^.!?]{{0,40}}\b{_HOME}\b|\bfind (?:me|us) |\bplace us\b|(?<!will )\brebook (?:me|us)\b"
    rf"|\bneed (?:an?|another|somewhere|\w+ bedrooms?)\b|\bnew {_HOME}\b|\bsomewhere to stay\b"
)


def qualifies(ticket):
    """Any one is enough: a cancellation within 30 days, no access, or an unreachable host."""
    if ticket.host_cancelled_at:
        if 0 <= (ticket.check_in - ticket.host_cancelled_at.date()).days <= 30:
            return True
    text = normalise(ticket.message)
    if _NO_ACCESS.search(text):
        return True
    no_later_reply = (
        ticket.host_last_reply_at is None or ticket.host_last_reply_at <= ticket.opened_at)
    return no_later_reply and bool(_HOST_SILENT.search(text))


def wants(ticket):
    """Return "refund" or "rebooking". A clear message comes before the request type."""
    text = normalise(ticket.message)
    refund = bool(_REFUND.search(_NEGATED_REFUND.sub(" ", text)))
    rebook = bool(_REBOOK.search(_NEGATED_HOME.sub(" ", text)))
    if refund != rebook:
        return "refund" if refund else "rebooking"
    if ticket.requested in ("refund", "rebooking"):
        return ticket.requested
    return "rebooking"  # Undecided: a hold still leaves a refund possible.
