"""Offline Python exception-handling exercise for Day 1, Module 5.8."""

from dataclasses import dataclass
from typing import Callable, Optional


class TransientLookupError(Exception):
    """The read failed temporarily."""


@dataclass(frozen=True)
class LookupResult:
    status: str
    draft: Optional[str] = None


def validate_ticket_id(ticket_id: str) -> str:
    if not ticket_id.startswith("T-") or not ticket_id[2:].isdigit():
        raise ValueError("Expected a synthetic ticket ID such as T-102.")
    return ticket_id


def load_with_fallback(
    ticket_id: str, lookup: Callable[[str], str], attempts: int = 3
) -> LookupResult:
    ticket_id = validate_ticket_id(ticket_id)
    if attempts < 1:
        raise ValueError("Set at least one attempt.")
    for _ in range(attempts):
        try:
            draft = lookup(ticket_id)
        except TransientLookupError:
            continue
        else:
            if not draft.strip():
                return LookupResult("manual_review")
            return LookupResult("draft_ready", draft)
    return LookupResult("manual_review")


def make_fixture(failures: int) -> Callable[[str], str]:
    attempts = 0

    def lookup(ticket_id: str) -> str:
        nonlocal attempts
        attempts += 1
        if attempts <= failures:
            raise TransientLookupError("Simulated read failure")
        return f"{ticket_id}: scanner at Bay 6 jams."

    return lookup


if __name__ == "__main__":
    print("Transient recovery:", load_with_fallback("T-102", make_fixture(1)))
    print("Exhausted retries:", load_with_fallback("T-102", make_fixture(3)))
    try:
        load_with_fallback("bad-id", make_fixture(0))
    except ValueError as error:
        print("Invalid input:", error)
