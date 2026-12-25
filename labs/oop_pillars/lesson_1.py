from abc import ABC, abstractmethod


class Ticket:
    def __init__(self, ticket_id: int):
        if type(ticket_id) is not int or ticket_id <= 0:
            raise ValueError("positive integer ID required")
        self.ticket_id = ticket_id
        self._status = "open"

    @property
    def status(self) -> str:
        return self._status

    def close(self) -> None:
        self._status = "closed"


class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> str:
        """Return a local demonstration receipt."""


class EmailNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"email: {message}"


class SmsNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"sms: {message}"


class TicketService:
    def __init__(self, notifier: Notifier):
        self.notifier = notifier

    def close_ticket(self, ticket: Ticket) -> str:
        ticket.close()
        return self.notifier.send(f"T{ticket.ticket_id} {ticket.status}")


if __name__ == "__main__":
    a, b = Ticket(1), Ticket(2)
    print(TicketService(EmailNotifier()).close_ticket(a))
    print("A:", a.status, "B:", b.status)
    print(TicketService(SmsNotifier()).close_ticket(b))
    print("B:", b.status)
