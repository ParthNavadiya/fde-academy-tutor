"""Small offline analogues for cited retrieval and an approved local update."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Passage:
    source_id: str
    tenant: str
    effective_from: date
    effective_until: Optional[date]
    text: str


POLICIES = (
    Passage("returns-v1", "demo", date(2026, 1, 1), date(2026, 4, 1), "Return window: 14 days."),
    Passage("returns-v2", "demo", date(2026, 4, 1), None, "Return window: 30 days."),
    Passage("returns-other", "other", date(2026, 1, 1), None, "Return window: 60 days."),
)


def find_evidence(tenant: str, on: date, term: str) -> list[Passage]:
    """Deterministic keyword retrieval, with date and tenant filtering."""
    return [
        passage for passage in POLICIES
        if passage.tenant == tenant
        and passage.effective_from <= on
        and (passage.effective_until is None or on < passage.effective_until)
        and term.casefold() in passage.text.casefold()
    ]


@dataclass(frozen=True)
class Proposal:
    action_id: str
    order_id: str
    wanted_status: str
    expected_version: int


class MockOrderDesk:
    """In-memory teaching fixture. A real backend needs transactional storage."""

    def __init__(self) -> None:
        self.orders = {"O-203": ("pending", 1)}
        self.applied: dict[str, Proposal] = {}

    def apply(self, proposal: Proposal, role: str, approved: bool) -> str:
        if role != "dispatcher" or not approved:
            return "denied"
        existing = self.applied.get(proposal.action_id)
        if existing is not None:
            return "already_applied" if existing == proposal else "conflict"
        current = self.orders.get(proposal.order_id)
        if current is None:
            return "missing"
        if current[1] != proposal.expected_version:
            return "stale"
        if proposal.wanted_status != "delayed":
            return "invalid_status"
        self.orders[proposal.order_id] = (proposal.wanted_status, current[1] + 1)
        self.applied[proposal.action_id] = proposal
        return "applied"


if __name__ == "__main__":
    evidence = find_evidence("demo", date(2026, 3, 5), "return")
    print("Historical answer with citation:", [(hit.text, hit.source_id) for hit in evidence])
    desk = MockOrderDesk()
    draft = Proposal("A-1", "O-203", "delayed", 1)
    print("Unapproved:", desk.apply(draft, "dispatcher", approved=False))
    print("Approved:", desk.apply(draft, "dispatcher", approved=True))
    print("Repeated:", desk.apply(draft, "dispatcher", approved=True))
