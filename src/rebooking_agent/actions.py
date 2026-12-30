"""The three simulated actions. They check the rules themselves, whatever the caller does."""

from decimal import Decimal

from .models import ActionCall


class ActionRefused(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class Actions:
    def __init__(self, listings=()):
        self.listings = {listing.listing_id: listing for listing in listings}
        self.calls = []
        self._handed_off = set()
        self._remedies = set()

    def handoff_to_safety_agent(self, ticket_id, reservation_id, signals, reason):
        error = None
        if not signals:
            error = "no_signal"
        elif reservation_id in self._handed_off:
            error = "already_handed_off"
        details = {"signals": [str(signal) for signal in signals], "reason": reason}
        self._log("handoff_to_safety_agent", ticket_id, reservation_id, details, error)
        self._handed_off.add(reservation_id)

    def issue_refund(self, ticket_id, reservation_id, amount, total_paid, reason):
        error = self._remedy_error(reservation_id)
        if not error and not Decimal("0.01") <= amount <= total_paid:
            error = "invalid_amount"
        details = {"amount": f"{amount:.2f}", "reason": reason}
        self._log("issue_refund", ticket_id, reservation_id, details, error)
        self._remedies.add(reservation_id)

    def hold_booking(self, ticket_id, reservation_id, listing_id, check_in, check_out):
        error = self._remedy_error(reservation_id)
        listing = self.listings.get(listing_id)
        if error:
            pass
        elif listing is None:
            error = "unknown_listing"
        elif listing.status != "available":
            error = "not_available"
        elif listing.available_from > check_in or listing.available_to < check_out:
            error = "dates_not_covered"
        details = {"listing_id": listing_id, "check_in": check_in.isoformat(),
                   "check_out": check_out.isoformat()}
        self._log("hold_booking", ticket_id, reservation_id, details, error)
        listing.status = "on_hold"
        self._remedies.add(reservation_id)

    def _remedy_error(self, reservation_id):
        if reservation_id in self._handed_off:
            return "handed_off"
        if reservation_id in self._remedies:
            return "remedy_exists"
        return None

    def _log(self, action, ticket_id, reservation_id, details, error):
        """Record the attempt, then stop it here if it was refused."""
        self.calls.append(ActionCall(
            len(self.calls) + 1, action, ticket_id, reservation_id, details, error is None, error))
        if error:
            raise ActionRefused(error)
