class Ticket:
    def __init__(self, ticket_id: int):
        if type(ticket_id) is not int or ticket_id <= 0:
            raise ValueError("positive integer ID required")
        self.ticket_id = ticket_id
        self._status = "open"
        self._history = ["open"]

    @property
    def status(self) -> str:
        return self._status

    @property
    def history(self) -> tuple[str, ...]:
        return tuple(self._history)

    def _transition(self, expected: str, target: str) -> None:
        if self._status != expected:
            raise ValueError(f"cannot move {self._status} to {target}")
        self._status = target
        self._history.append(target)

    def resolve(self) -> None:
        self._transition("open", "resolved")

    def close(self) -> None:
        self._transition("resolved", "closed")


if __name__ == "__main__":
    a = Ticket(1)
    try:
        a.close()
    except ValueError as error:
        print("rejected:", error)
    print("unchanged:", a.status, a.history)
    a.resolve()
    snapshot = a.history
    a.close()
    print("final:", a.status, a.history)
    print("snapshot:", snapshot)
