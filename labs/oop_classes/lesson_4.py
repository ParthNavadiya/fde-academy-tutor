class Ticket:
    DEFAULT_QUEUE = "support"

    def __init__(self, ticket_id: int, title: str, priority: str = "medium"):
        if type(ticket_id) is not int or ticket_id <= 0:
            raise ValueError("ticket_id must be a positive integer")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be nonblank text")
        self.ticket_id = ticket_id
        self.title = title.strip()
        self._status = "open"
        self._comments: list[str] = []
        self.priority = priority

    @property
    def priority(self) -> str:
        return self._priority

    @priority.setter
    def priority(self, value: str) -> None:
        if not isinstance(value, str) or value not in ("low", "medium", "high"):
            raise ValueError("priority must be low, medium or high")
        self._priority = value

    @property
    def status(self) -> str:
        return self._status

    @property
    def comments(self) -> tuple[str, ...]:
        return tuple(self._comments)

    @property
    def comment_count(self) -> int:
        return len(self._comments)

    def add_comment(self, text: str) -> None:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("comment must be nonblank text")
        self._comments.append(text.strip())

    def mark_closed(self) -> None:
        self._status = "closed"


def demonstrate_shared_class_list():
    # Intentionally buggy demonstration, isolated from the Ticket class.
    class BadTicket:
        comments = []
    a, b = BadTicket(), BadTicket()
    a.comments.append("A only")
    return list(a.comments), list(b.comments)


if __name__ == "__main__":
    a = Ticket(1, "Outage")
    b = Ticket(2, "Filter")
    a.DEFAULT_QUEUE = "vip"  # Shadows class constant for this instance.
    print("queues:", a.DEFAULT_QUEUE, b.DEFAULT_QUEUE, Ticket.DEFAULT_QUEUE)
    a.priority = "high"
    try:
        a.priority = "urgent"
    except ValueError as error:
        print("rejected:", error)
    a.add_comment("Investigate")
    snapshot = a.comments
    a.add_comment("Resolved")
    a.mark_closed()
    print("A:", a.priority, a.status, a.comment_count)
    print("B:", b.priority, b.status, b.comment_count)
    print("snapshot:", snapshot)
    print("shared bug:", demonstrate_shared_class_list())
    try:
        a.status = "open"
    except AttributeError:
        print("read-only status: assignment rejected")
