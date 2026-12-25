from pathlib import Path
from .domain import Invoice

MAX_BYTES = 64_000
MAX_RECORDS = 100


def load_invoice(path: Path) -> Invoice:
    with path.open("rb") as source:
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("invoice file exceeds limit")
    return Invoice.model_validate_json(raw)


def iter_invoices(path: Path):
    """Bounded JSON Lines input: one invoice per nonblank line."""
    with path.open("rb") as source:
        for index in range(MAX_RECORDS + 1):
            raw = source.readline(MAX_BYTES + 1)
            if not raw:
                return
            if index == MAX_RECORDS or len(raw) > MAX_BYTES:
                raise ValueError("batch exceeds record or line limit")
            if raw.strip():
                yield Invoice.model_validate_json(raw)
