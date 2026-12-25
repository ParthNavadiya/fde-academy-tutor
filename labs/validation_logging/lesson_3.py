import json
import logging
import re
import sys
from time import perf_counter
from typing import Protocol


class Retriever(Protocol):
    def search(self, query: str) -> list[str]: ...


class FakeRetriever:
    def __init__(self, mode="ok"):
        self.mode = mode
        self.calls = 0

    def search(self, query: str) -> list[str]:
        self.calls += 1
        if self.mode == "timeout":
            raise TimeoutError("private dependency details")
        if self.mode == "connection":
            raise ConnectionError("private connection details")
        if self.mode == "bug":
            raise TypeError("private implementation details")
        if self.mode == "invalid":
            return [" "]
        if self.mode == "empty":
            return []
        return ["synthetic document A", "synthetic document B"]


class JsonFormatter(logging.Formatter):
    def format(self, record):
        # All values are assembled by the workflow, not taken from customer text.
        data = {
            "level": record.levelname,
            "event": record.event,
            "request_id": record.request_id,
            "status": record.status,
            "error_code": record.error_code,
            "result_count": record.result_count,
            "duration_ms": record.duration_ms,
        }
        return json.dumps(data, separators=(",", ":"))


def make_logger(stream):
    logger = logging.Logger("retrieval.demo", level=logging.INFO)
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    return logger


def run_retrieval(
    query: str, retriever: Retriever, request_id: str, logger: logging.Logger,
    clock=perf_counter
) -> tuple[str, int]:
    # Use server-assigned correlation IDs; do not accept arbitrary text as IDs.
    if not isinstance(request_id, str) or not re.fullmatch(r"[0-9a-f]{32}", request_id):
        raise ValueError("invalid application request ID")
    started = clock()

    def finish(level, status, code, count):
        elapsed = round((clock() - started) * 1000)
        logger.log(level, "retrieval.completed", extra={
            "event": "retrieval.completed", "request_id": request_id,
            "status": status, "error_code": code,
            "result_count": count, "duration_ms": elapsed,
        })
        return status, count

    if not isinstance(query, str) or not query.strip() or len(query) > 1000:
        return finish(logging.WARNING, "rejected", "invalid_query", 0)
    try:
        docs = retriever.search(query)
    except (TimeoutError, ConnectionError):
        return finish(logging.WARNING, "failed", "dependency_unavailable", 0)
    except Exception:
        finish(logging.ERROR, "failed", "unexpected_error", 0)
        raise
    if not isinstance(docs, list) or any(
        not isinstance(doc, str) or not doc.strip() for doc in docs
    ):
        return finish(logging.ERROR, "failed", "invalid_response", 0)
    if not docs:
        return finish(logging.INFO, "no_results", "none", 0)
    return finish(logging.INFO, "success", "none", len(docs))


if __name__ == "__main__":
    logger = make_logger(sys.stdout)
    for n, mode in enumerate(["ok", "empty", "timeout", "invalid", "bug"], 1):
        times = iter([1.0, 1.125])
        try:
            status, count = run_retrieval(
                "private customer query", FakeRetriever(mode),
                f"{n:032x}", logger, times.__next__
            )
            print("outcome:", status, count)
        except TypeError:
            print("unexpected error propagated")
