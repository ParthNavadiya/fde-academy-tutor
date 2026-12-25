import csv
from io import StringIO
from typing import Protocol


class Parser(Protocol):
    def parse(self, text: str) -> list[str]: ...


class TextParser:
    def parse(self, text: str) -> list[str]:
        return [line.strip() for line in text.splitlines() if line.strip()]


class CsvParser:
    def parse(self, text: str) -> list[str]:
        return [" | ".join(row) for row in csv.reader(StringIO(text, newline="")) if row]


class PipeParser:
    def parse(self, text: str) -> list[str]:
        return [part.strip() for part in text.split("|") if part.strip()]


def summarize(rows: list[str]) -> str:
    return f"records: {len(rows)}"


class ProcessingService:
    def __init__(self, parsers: dict[str, Parser]):
        self.parsers = dict(parsers)

    def process(self, kind: str, text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        if not isinstance(kind, str) or kind not in self.parsers:
            raise ValueError("unsupported format")
        rows = self.parsers[kind].parse(text)
        return summarize(rows)


if __name__ == "__main__":
    original = {"text": TextParser(), "csv": CsvParser()}
    service = ProcessingService(original)
    print("text:", service.process("text", "A\n\nB"))
    print("csv:", service.process("csv", "A,1\nB,2"))
    extended = ProcessingService({**original, "pipe": PipeParser()})
    print("pipe:", extended.process("pipe", "A | B | C"))
    try:
        service.process("pipe", "A | B")
    except ValueError as error:
        print("original rejected:", error)
