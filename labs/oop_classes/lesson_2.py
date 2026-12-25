class Ticket:
    def __init__(self, ticket_id: int, title: str):
        if type(ticket_id) is not int:
            raise TypeError("ticket_id must be an integer")
        if ticket_id <= 0:
            raise ValueError("ticket_id must be positive")
        if not isinstance(title, str):
            raise TypeError("title must be text")
        if not title.strip():
            raise ValueError("title cannot be blank")

        self.ticket_id = ticket_id
        self.title = title.strip()
        self.status = "open"
        self.comments: list[str] = []

    def add_comment(self, comment: str) -> None:
        if not isinstance(comment, str):
            raise TypeError("comment must be text")
        if not comment.strip():
            raise ValueError("comment cannot be blank")
        self.comments.append(comment.strip())

    def mark_closed(self) -> None:
        # Repeating this operation keeps the same closed state.
        self.status = "closed"


if __name__ == "__main__":
    a = Ticket(1, " Outage ")
    b = Ticket(2, "Filter")
    a.add_comment("Customer contacted")
    a.mark_closed()
    print("A:", a.title, a.status, a.comments)
    print("B:", b.title, b.status, b.comments)
    alias = a
    alias.add_comment("Follow-up")
    print("alias:", alias is a, a.comments)
    for ticket_id, title in [(True, "Outage"), (0, "Outage"), (2, " ")]:
        try:
            Ticket(ticket_id, title)
        except (TypeError, ValueError) as error:
            print(type(error).__name__, str(error))
