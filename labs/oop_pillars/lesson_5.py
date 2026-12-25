from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


@runtime_checkable
class Notifier(Protocol):
    def send(self, message: str) -> str: ...


class BaseNotifier(ABC):
    @abstractmethod
    def send(self, message: str) -> str:
        """Return a local demonstration receipt."""


class ConsoleNotifier(BaseNotifier):
    def send(self, message: str) -> str:
        return f"console: {message}"


class PlainNotifier:
    def send(self, message: str) -> str:
        return f"plain: {message}"


class WrongSignature:
    def send(self) -> str:
        return "wrong"


def notify(notifier: Notifier, message: str) -> str:
    return notifier.send(message)


if __name__ == "__main__":
    plain = PlainNotifier()
    print(notify(ConsoleNotifier(), "review"))
    print(notify(plain, "review"))
    print("plain ABC:", isinstance(plain, BaseNotifier))
    print("plain Protocol:", isinstance(plain, Notifier))
    try:
        BaseNotifier()
    except TypeError:
        print("abstract class: cannot instantiate")
    wrong = WrongSignature()
    print("wrong signature Protocol:", isinstance(wrong, Notifier))
    try:
        notify(wrong, "review")
    except TypeError:
        print("wrong signature: call failed")
