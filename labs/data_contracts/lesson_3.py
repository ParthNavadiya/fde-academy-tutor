def calculate_total(quantity: int, unit_price_paise: int) -> int:
    return quantity * unit_price_paise


def checked_total(quantity: int, unit_price_paise: int) -> int:
    if type(quantity) is not int or type(unit_price_paise) is not int:
        raise TypeError("quantity and price must be integers")
    if quantity <= 0 or unit_price_paise < 0:
        raise ValueError("positive quantity and nonnegative price required")
    return quantity * unit_price_paise


if __name__ == "__main__":
    print("annotated valid:", calculate_total(2, 1500))
    print("annotated wrong type:", repr(calculate_total("2", 3)))
    print("bool is int subclass:", isinstance(True, int))
    print("checked valid:", checked_total(2, 1500))
    for quantity, price in [("2", 3), (True, 3), (0, 1500), (1, -1)]:
        try:
            checked_total(quantity, price)
        except (TypeError, ValueError) as error:
            print(type(error).__name__ + ":", error)
