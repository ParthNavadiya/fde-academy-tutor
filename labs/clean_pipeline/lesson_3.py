from functools import wraps
from typing import Protocol


def record_outcome(events: list[str]):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            events.append("start:" + function.__name__)
            try:
                result = function(*args, **kwargs)
            except Exception:
                events.append("error:" + function.__name__)
                raise
            events.append("success:" + function.__name__)
            return result
        return wrapper
    return decorate


class Summarizer(Protocol):
    def summarize(self, text: str) -> str: ...


class FakeSummarizer:
    def summarize(self, text: str) -> str:
        return f"words: {len(text.split())}"


class FailingSummarizer:
    def summarize(self, text: str) -> str:
        raise RuntimeError("provider unavailable")


class ReviewService:
    def __init__(self, provider: Summarizer):
        self.provider = provider

    def review(self, text: str) -> str:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("nonblank text required")
        return self.provider.summarize(text)


if __name__ == "__main__":
    events = []
    successful = record_outcome(events)(ReviewService(FakeSummarizer()).review)
    failing = record_outcome(events)(ReviewService(FailingSummarizer()).review)
    print("result:", successful("two words"))
    try:
        failing("two words")
    except RuntimeError as error:
        print("propagated:", error)
    print("events:", events)
    print("method:", successful.__name__)
