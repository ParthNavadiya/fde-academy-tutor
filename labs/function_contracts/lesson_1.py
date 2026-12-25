def validate_quantity(quantity: int) -> None:
    # bool is a subclass of int, so an exact type check is intentional.
    if type(quantity) is not int:
        raise TypeError("quantity must be an integer")
    if quantity < 0:
        raise ValueError("quantity cannot be negative")


def calculate_total(quantity: int, unit_paise: int) -> int:
    validate_quantity(quantity)
    if type(unit_paise) is not int:
        raise TypeError("unit_paise must be an integer")
    if unit_paise < 0:
        raise ValueError("price cannot be negative")
    return quantity * unit_paise


def filter_open_tickets(tickets: list[dict]) -> list[str]:
    # Precondition: upstream code has validated ticket ID and status.
    return [t["id"] for t in tickets if t["status"] == "open"]


if __name__ == "__main__":
    tickets = [{"id": "T1", "status": "open"},
               {"id": "T2", "status": "closed"}]
    print("total:", calculate_total(3, 2500))
    print("zero:", calculate_total(0, 2500))
    for invalid in (-1, "3", True):
        try:
            calculate_total(invalid, 2500)
        except (TypeError, ValueError) as error:
            print(type(error).__name__, str(error))
    print("open:", filter_open_tickets(tickets))
