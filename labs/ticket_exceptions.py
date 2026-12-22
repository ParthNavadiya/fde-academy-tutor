"""Module 5.8: application-specific failures and cleanup."""

class TicketNotFoundError(Exception):
    pass

class InvalidCostError(Exception):
    pass

TICKETS = {101: {"title": "AC Repair", "cost": 2500},
           102: {"title": "Water Leak", "cost": 1500}}

def get_ticket(ticket_id):
    if ticket_id not in TICKETS:
        raise TicketNotFoundError("Ticket does not exist")
    return TICKETS[ticket_id].copy()

def calculate_cost(quantity, unit_price):
    if type(quantity) is not int or type(unit_price) is not int:
        raise InvalidCostError("Use integer quantities and prices in smallest currency units")
    if quantity < 0 or unit_price < 0:
        raise InvalidCostError("Cost inputs cannot be negative")
    return quantity * unit_price

def process_ticket(ticket_id):
    try:
        ticket = get_ticket(ticket_id)
    except TicketNotFoundError as exc:
        print(f"Request failed: {exc}")
        return None
    else:
        print(ticket)
        return ticket
    finally:
        print("Processing completed")

if __name__ == "__main__":
    assert process_ticket(101)["title"] == "AC Repair"
    assert process_ticket(999) is None
    assert calculate_cost(5, 100) == 500
    try:
        calculate_cost(-5, 100)
    except InvalidCostError:
        print("Invalid cost correctly rejected")
    else:
        raise AssertionError("Invalid cost accepted")
