from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")
MAX_INVOICE_ID = 2**63 - 1


def normalize_invoice_id(value: int | str) -> int:
    if type(value) is int:
        invoice_id = value
    elif isinstance(value, str):
        if not 1 <= len(value) <= 19 or not value.isascii() or not value.isdecimal():
            raise ValueError("ID must contain 1 to 19 ASCII digits")
        invoice_id = int(value)
    else:
        raise TypeError("ID must be an integer or digit string")
    if not 1 <= invoice_id <= MAX_INVOICE_ID:
        raise ValueError("ID outside positive signed 64-bit range")
    return invoice_id


def lookup_title(records: dict[int, str], invoice_id: int) -> str | None:
    return records.get(invoice_id)


def display_title(title: str | None = None) -> str:
    return "Not found" if title is None else title


def first_or_none(items: Sequence[T]) -> T | None:
    return items[0] if items else None


if __name__ == "__main__":
    records: dict[int, str] = {1: "Invoice A"}
    print("normalized:", normalize_invoice_id("001"))
    print("found:", display_title(lookup_title(records, 1)))
    print("missing:", display_title(lookup_title(records, 2)))
    print("generic:", first_or_none([1, 2]), first_or_none(["A", "B"]), first_or_none([]))
    for value in [True, "1.5", "１２", "0", str(MAX_INVOICE_ID + 1)]:
        try:
            normalize_invoice_id(value)
        except (TypeError, ValueError) as error:
            print(type(error).__name__ + ":", error)
