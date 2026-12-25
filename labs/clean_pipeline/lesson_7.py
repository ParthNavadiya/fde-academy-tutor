from typing import Protocol


class Summarizer(Protocol):
    def summarize(self, text: str) -> str: ...


class HealthCheck(Protocol):
    def healthy(self) -> bool: ...


class CountSummarizer:
    def summarize(self, text: str) -> str:
        return f"words: {len(text.split())}"


class PrefixSummarizer:
    def summarize(self, text: str) -> str:
        return "summary: " + text[:20]


class BrokenSummarizer:
    def summarize(self, text: str) -> str:
        return None  # deliberately violates the return contract


class ReviewService:
    def __init__(self, provider: Summarizer):
        self.provider = provider

    def review(self, text: str) -> str:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("nonblank text required")
        output = self.provider.summarize(text)
        if not isinstance(output, str) or not output.strip():
            raise ValueError("provider must return nonblank text")
        return output


if __name__ == "__main__":
    for provider in (CountSummarizer(), PrefixSummarizer()):
        print(type(provider).__name__, ReviewService(provider).review("alpha beta"))
    try:
        ReviewService(BrokenSummarizer()).review("alpha beta")
    except ValueError as error:
        print("contract rejected:", error)
    print("health required by review:", False)
