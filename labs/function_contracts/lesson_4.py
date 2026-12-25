def capture(a, *args, **kwargs):
    return a, args, kwargs


def sum_amounts(*amounts: int) -> int:
    if any(type(value) is not int or value < 0 for value in amounts):
        raise ValueError("amounts must be non-negative integers")
    return sum(amounts)


def build_review(invoice_id: str, *, priority: str = "normal",
                 note: str = "") -> dict:
    if priority not in ("normal", "high"):
        raise ValueError("unsupported review priority")
    if not isinstance(invoice_id, str) or not invoice_id:
        raise ValueError("invoice_id is required")
    if not isinstance(note, str):
        raise TypeError("note must be text")
    return {"invoice_id": invoice_id, "priority": priority, "note": note}


def safe_options(raw: dict) -> dict:
    # Reject rather than blindly forward unexpected customer fields.
    if raw.keys() - {"priority", "note"}:
        raise ValueError("unexpected review option")
    return dict(raw)


if __name__ == "__main__":
    print("capture:", capture(5, *[6, 7], **{"x": 8}))
    print("sum:", sum_amounts(*[2500, 5000]))
    print("review:", build_review("INV-101", **safe_options({"priority": "high"})))
    try:
        safe_options({"approved": True})
    except ValueError as error:
        print("rejected:", error)
    try:
        build_review("INV-101", **{"invoice_id": "INV-102"})
    except TypeError:
        print("duplicate argument rejected")
