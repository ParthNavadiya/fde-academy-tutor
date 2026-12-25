from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class InvoiceLine:
    sku: str
    quantity: int
    unit_price_paise: int

    def __post_init__(self) -> None:
        if not isinstance(self.sku, str) or not self.sku.strip():
            raise ValueError("nonblank SKU required")
        if type(self.quantity) is not int or type(self.unit_price_paise) is not int:
            raise TypeError("quantity and price must be integers")
        if self.quantity <= 0 or self.unit_price_paise < 0:
            raise ValueError("positive quantity and nonnegative price required")

    def total_paise(self) -> int:
        return self.quantity * self.unit_price_paise


@dataclass
class InvoiceDraft:
    invoice_id: int
    lines: list[InvoiceLine] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class FrozenWithList:
    notes: list[str] = field(default_factory=list)


if __name__ == "__main__":
    a, b = InvoiceDraft(1), InvoiceDraft(2)
    a.notes.append("Review")
    a.lines.append(InvoiceLine("A", 2, 1500))
    print("A notes:", a.notes, "B notes:", b.notes)
    print("A lines:", len(a.lines), "B lines:", len(b.lines))
    original = a.lines[0]
    updated = replace(original, quantity=3)
    print("original:", original.total_paise(), "replacement:", updated.total_paise())
    try:
        replace(original, quantity=0)
    except ValueError as error:
        print("replace rejected:", error)
    try:
        original.quantity = 4
    except AttributeError:
        print("frozen assignment: rejected")
    nested = FrozenWithList()
    nested.notes.append("Mutable inside")
    print("frozen nested:", nested.notes)
