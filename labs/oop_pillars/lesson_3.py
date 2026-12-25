from typing import Protocol


class Notifier(Protocol):
    def send(self, message: str) -> str: ...


class EmailNotifier:
    def send(self, message: str) -> str:
        return f"email: {message}"


class ConsoleNotifier:
    def send(self, message: str) -> str:
        return f"console: {message}"


class RecordingNotifier:
    def __init__(self):
        self.messages: list[str] = []

    def send(self, message: str) -> str:
        self.messages.append(message)
        return "recorded"


class EscalationService:
    def __init__(self, notifier: Notifier):
        self.notifier = notifier

    def escalate(self, ticket_id: int) -> str:
        if type(ticket_id) is not int or ticket_id <= 0:
            raise ValueError("positive integer ID required")
        return self.notifier.send(f"T{ticket_id} needs review")


if __name__ == "__main__":
    print(EscalationService(EmailNotifier()).escalate(1))
    print(EscalationService(ConsoleNotifier()).escalate(1))
    fake = RecordingNotifier()
    print(EscalationService(fake).escalate(2))
    print("calls:", fake.messages)
