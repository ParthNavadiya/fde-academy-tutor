def invoice_total(lines: list[tuple[int, int]]) -> int:
    # Input is already validated: (quantity, unit_paise) pairs.
    return sum(quantity * unit_paise for quantity, unit_paise in lines)


def with_flag(flags: list[str], flag: str) -> list[str]:
    # Create a new list; do not change the caller's list.
    return [*flags, flag]


def display_total(total: int) -> None:
    print("display:", total)


if __name__ == "__main__":
    lines = [(3, 2500), (2, 1000)]
    total = invoice_total(lines)
    print("returned:", total)
    returned = display_total(total)
    print("print returns:", returned)
    original = ["mismatch"]
    updated = with_flag(original, "large_total")
    print("original:", original)
    print("updated:", updated)
    print("repeat:", invoice_total(lines) == total)
