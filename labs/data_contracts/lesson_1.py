from dataclasses import asdict, dataclass


@dataclass
class InvoiceLine:
    sku: str
    quantity: int
    unit_price_paise: int

    def total_paise(self) -> int:
        return self.quantity * self.unit_price_paise


if __name__ == "__main__":
    first = InvoiceLine("A", 2, 1500)
    same = InvoiceLine("A", 2, 1500)
    print("repr:", first)
    print("equal:", first == same, "identical:", first is same)
    print("total:", first.total_paise())
    print("dict:", asdict(first))
    invalid = InvoiceLine("A", "2", 3)
    print("unchecked type:", type(invalid.quantity).__name__)
    print("unchecked result:", repr(invalid.total_paise()))
