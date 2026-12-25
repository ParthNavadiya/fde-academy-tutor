def parse_quantity(raw: str) -> int:
    """Accept integer text and require a quantity from 1 to 1000."""
    if not isinstance(raw, str):
        raise ValueError("quantity must be text")
    quantity = int(raw)
    if not 1 <= quantity <= 1000:
        raise ValueError("quantity outside range")
    return quantity


def review_quantities(records):
    results = []
    for raw in records:
        try:
            quantity = parse_quantity(raw)
        except ValueError:
            results.append("review: invalid quantity")
        else:
            results.append(f"accepted: {quantity}")
    return results


if __name__ == "__main__":
    for result in review_quantities(["4", "abc", "0", "12", "1001"]):
        print(result)
