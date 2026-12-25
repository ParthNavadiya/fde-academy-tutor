from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable, Iterator, Protocol


@dataclass(frozen=True)
class ReviewRequest:
    tenant: str
    document_id: str
    text: str

    def __post_init__(self):
        for value in (self.tenant, self.document_id):
            if not isinstance(value, str) or not value.strip() or len(value) > 64:
                raise ValueError("tenant and document ID require 1 to 64 characters")
        if not isinstance(self.text, str) or not self.text.strip() or len(self.text) > 10000:
            raise ValueError("document requires 1 to 10000 characters")

    def fingerprint(self) -> str:
        return sha256(self.text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ReviewResult:
    tenant: str
    document_id: str
    fingerprint: str
    summary: str


class Summarizer(Protocol):
    def summarize(self, text: str) -> str: ...


class Repository(Protocol):
    def get(self, tenant: str, document_id: str) -> ReviewResult | None: ...
    def save(self, result: ReviewResult) -> None: ...


class MemoryRepository:
    def __init__(self):
        self.rows: dict[tuple[str, str], ReviewResult] = {}

    def get(self, tenant: str, document_id: str) -> ReviewResult | None:
        return self.rows.get((tenant, document_id))

    def save(self, result: ReviewResult) -> None:
        self.rows[result.tenant, result.document_id] = result


class RecordingSummarizer:
    def __init__(self):
        self.calls = 0

    def summarize(self, text: str) -> str:
        self.calls += 1
        return f"words: {len(text.split())}"


class ReviewService:
    def __init__(self, provider: Summarizer, repository: Repository):
        self.provider = provider
        self.repository = repository

    def review(self, request: ReviewRequest) -> ReviewResult:
        digest = request.fingerprint()
        old = self.repository.get(request.tenant, request.document_id)
        if old is not None:
            if old.fingerprint != digest:
                raise ValueError("document ID already used with different content")
            return old
        summary = self.provider.summarize(request.text)
        if not isinstance(summary, str) or not summary.strip():
            raise ValueError("invalid provider response")
        result = ReviewResult(request.tenant, request.document_id, digest, summary)
        self.repository.save(result)
        return result

    def review_many(self, requests: Iterable[ReviewRequest]) -> Iterator[ReviewResult]:
        for request in requests:
            yield self.review(request)


if __name__ == "__main__":
    provider = RecordingSummarizer()
    repository = MemoryRepository()
    service = ReviewService(provider, repository)
    a = ReviewRequest("a", "D1", "alpha beta")
    b = ReviewRequest("b", "D1", "gamma")
    stream = service.review_many([a, a, b])
    print("before:", provider.calls)
    print("first:", next(stream).summary, "calls:", provider.calls)
    print("replay:", next(stream).summary, "calls:", provider.calls)
    print("other tenant:", next(stream).summary, "calls:", provider.calls)
    try:
        service.review(ReviewRequest("a", "D1", "changed"))
    except ValueError as error:
        print("conflict:", error)
    print("rows:", len(repository.rows), "calls:", provider.calls)
