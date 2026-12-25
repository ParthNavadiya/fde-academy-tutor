def quote(qty: int, /, unit_paise: int = 2500, *,
          discount_paise: int = 0) -> int:
    # All arguments in this teaching contract are exact non-negative ints.
    if any(type(value) is not int for value in
           (qty, unit_paise, discount_paise)):
        raise TypeError("quote inputs must be integers")
    if min(qty, unit_paise, discount_paise) < 0:
        raise ValueError("quote inputs cannot be negative")
    total = qty * unit_paise
    if discount_paise > total:
        raise ValueError("discount exceeds total")
    return total - discount_paise


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    if tags is None:
        tags = []
    tags.append(tag)
    return tags


def demonstrate_shared_default():
    # Deliberate bug, isolated so repeated demonstrations start clean.
    def bad_add(tag, tags=[]):
        tags.append(tag)
        return tags
    first = bad_add("urgent").copy()
    second = bad_add("billing").copy()
    return first, second


if __name__ == "__main__":
    print("default quote:", quote(3))
    print("named quote:", quote(4, unit_paise=1200, discount_paise=800))
    print("shared:", demonstrate_shared_default())
    print("fresh:", add_tag("urgent"), add_tag("billing"))
    try:
        quote(3, 2500, 100)
    except TypeError:
        print("keyword-only discount rejected positional call")
