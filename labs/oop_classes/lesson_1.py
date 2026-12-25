class Ticket:
    def __init__(self, ticket_id: int, title: str):
        self.ticket_id = ticket_id
        self.title = title
        self.status = "open"

    def mark_closed(self) -> None:
        self.status = "closed"

    def summary(self) -> str:
        return f"T{self.ticket_id}: {self.title} ({self.status})"


if __name__ == "__main__":
    a = Ticket(1, "Outage")
    b = Ticket(2, "Filter")
    print("before:", a.summary(), b.summary(), sep=" | ")
    a.mark_closed()
    print("after:", a.status, b.status)
    # A bound method supplies the receiving object automatically.
    Ticket.mark_closed(b)
    print("explicit self:", b.status)
    alias = a
    print("same object:", alias is a)
    print("distinct objects:", a is not b)
