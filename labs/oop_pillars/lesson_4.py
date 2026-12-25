class Ticket:
    def __init__(self, ticket_id: int, title: str):
        if type(ticket_id) is not int or ticket_id <= 0:
            raise ValueError("positive integer ID required")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("nonblank title required")
        self.ticket_id = ticket_id
        self.title = title.strip()

    def summary(self) -> str:
        return f"T{self.ticket_id}: {self.title}"


class PriorityTicket(Ticket):
    def __init__(self, ticket_id: int, title: str, priority: str):
        super().__init__(ticket_id, title)
        if priority not in ("low", "medium", "high"):
            raise ValueError("invalid priority")
        self.priority = priority

    def summary(self) -> str:
        return f"{super().summary()} [{self.priority}]"


def show(ticket: Ticket) -> str:
    return ticket.summary()


if __name__ == "__main__":
    tickets = [Ticket(1, "Filter"), PriorityTicket(2, "Outage", "high")]
    for ticket in tickets:
        print(show(ticket))
    print("is Ticket:", isinstance(tickets[1], Ticket))
    print("MRO:", " -> ".join(c.__name__ for c in PriorityTicket.__mro__))
    try:
        PriorityTicket(0, "Outage", "high")
    except ValueError as error:
        print("base validation:", error)
