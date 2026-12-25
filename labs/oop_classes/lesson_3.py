class Ticket:
    def __init__(self, ticket_id: int, title: str):
        if not self.valid_id(ticket_id):
            raise ValueError("ticket_id must be a positive integer")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be nonblank text")
        self.ticket_id = ticket_id
        self.title = title.strip()
        self.status = "open"

    def mark_closed(self) -> None:
        self.status = "closed"

    @classmethod
    def from_dict(cls, data: dict):
        # A deliberately narrow local import contract; no authority fields.
        if not isinstance(data, dict):
            raise TypeError("ticket data must be a dict")
        if data.keys() != {"ticket_id", "title"}:
            raise ValueError("expected ticket_id and title only")
        return cls(data["ticket_id"], data["title"])

    @staticmethod
    def valid_id(value: object) -> bool:
        return type(value) is int and value > 0


class SupportTicket(Ticket):
    # Inherits the compatible constructor; deeper inheritance is Module 3.
    pass


if __name__ == "__main__":
    a = Ticket.from_dict({"ticket_id": 1, "title": "Outage"})
    b = SupportTicket.from_dict({"ticket_id": 2, "title": "Filter"})
    print("factory:", type(a).__name__, type(b).__name__)
    print("static:", Ticket.valid_id(1), Ticket.valid_id(True), Ticket.valid_id(0))
    a.mark_closed()
    print("instance:", a.status, b.status)
    try:
        Ticket.from_dict({"ticket_id": 1, "title": "Outage", "status": "closed"})
    except ValueError as error:
        print("rejected:", error)
