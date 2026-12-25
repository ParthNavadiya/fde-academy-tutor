import json
from dataclasses import dataclass
from typing import Protocol


class InvalidDocument(ValueError):
    pass


class ProviderUnavailable(RuntimeError):
    pass


class InvalidProviderResponse(RuntimeError):
    pass


class Summarizer(Protocol):
    def summarize(self, text: str) -> str: ...


class FakeSummarizer:
    def __init__(self, mode="ok"):
        self.mode = mode
        self.calls = 0

    def summarize(self, text: str) -> str:
        self.calls += 1
        if self.mode == "timeout":
            raise TimeoutError("internal provider detail")
        if self.mode == "connection":
            raise ConnectionError("internal connection detail")
        if self.mode == "invalid":
            return ""
        if self.mode == "bug":
            raise TypeError("unexpected programming error")
        return f"words: {len(text.split())}"


def extract_text(raw: str) -> str:
    if not isinstance(raw, str) or len(raw) > 20000:
        raise InvalidDocument("invalid document")
    try:
        document = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InvalidDocument("malformed JSON") from exc
    if not isinstance(document, dict):
        raise InvalidDocument("invalid document shape")
    text = document.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 10000:
        raise InvalidDocument("invalid document text")
    return text


def review(raw: str, provider: Summarizer) -> str:
    text = extract_text(raw)
    try:
        result = provider.summarize(text)
    except (TimeoutError, ConnectionError) as exc:
        raise ProviderUnavailable("provider temporarily unavailable") from exc
    if not isinstance(result, str) or not result.strip():
        raise InvalidProviderResponse("invalid provider response")
    return result


@dataclass(frozen=True)
class Outcome:
    status: int
    message: str


def boundary(raw: str, provider: Summarizer) -> Outcome:
    # These are illustrative HTTP-style outcomes, not a running endpoint.
    try:
        summary = review(raw, provider)
    except InvalidDocument:
        return Outcome(400, "document needs correction")
    except ProviderUnavailable:
        return Outcome(503, "provider temporarily unavailable")
    except InvalidProviderResponse:
        return Outcome(502, "invalid provider response")
    return Outcome(200, summary)


if __name__ == "__main__":
    valid = '{"text":"alpha beta"}'
    for raw, mode in [(valid, "ok"), ("{", "ok"),
                      (valid, "timeout"), (valid, "invalid")]:
        provider = FakeSummarizer(mode)
        result = boundary(raw, provider)
        print(result.status, result.message, "| calls:", provider.calls)

    try:
        review(valid, FakeSummarizer("timeout"))
    except ProviderUnavailable as exc:
        print("cause:", type(exc.__cause__).__name__)

    try:
        boundary(valid, FakeSummarizer("bug"))
    except TypeError:
        print("unexpected error propagated")
