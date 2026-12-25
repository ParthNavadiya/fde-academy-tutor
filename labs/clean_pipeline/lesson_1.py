from functools import wraps
from itertools import islice
from typing import Protocol


def trace(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        result = function(*args, **kwargs)
        print("completed:", function.__name__)
        return result
    return wrapper


def iter_documents(records):
    for text in records:
        if isinstance(text, str) and text.strip():
            yield text.strip()


class Summarizer(Protocol):
    def summarize(self, text: str) -> str: ...


class FakeSummarizer:
    def __init__(self):
        self.calls = 0

    def summarize(self, text: str) -> str:
        self.calls += 1
        return f"words: {len(text.split())}"


class ReviewService:
    def __init__(self, provider: Summarizer):
        self.provider = provider

    @trace
    def review(self, text: str) -> str:
        return self.provider.summarize(text)

    def review_many(self, records):
        for text in iter_documents(records):
            yield self.review(text)


if __name__ == "__main__":
    provider = FakeSummarizer()
    service = ReviewService(provider)
    stream = service.review_many([" Alpha beta ", " ", "Gamma", "Not consumed"])
    print("before:", provider.calls)
    print("first two:", list(islice(stream, 2)))
    print("calls:", provider.calls)
    stream.close()
