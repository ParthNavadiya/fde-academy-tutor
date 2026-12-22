"""Standalone OOP practice: run python3 labs/ticket_oop.py."""
class ServiceTicket:
    def __init__(self, ticket_id: int, title: str, priority: str):
        if not title.strip() or not self.validate_priority(priority):
            raise ValueError("Invalid title or priority")
        self.ticket_id = ticket_id
        self.title = title
        self.priority = priority
        self.status = "OPEN"
        self.technician = None

    def close(self):
        self.status = "CLOSED"

    def assign(self, technician: str):
        if self.status == "CLOSED" or not technician.strip():
            raise ValueError("Cannot assign this ticket")
        self.technician = technician

    @staticmethod
    def validate_priority(priority: str) -> bool:
        return priority in ("LOW", "MEDIUM", "HIGH")

if __name__ == "__main__":
    first = ServiceTicket(101, "AC Repair", "HIGH")
    second = ServiceTicket(102, "Water Leak", "MEDIUM")
    first.assign("Tech A")
    first.close()
    assert first.status == "CLOSED"
    assert second.status == "OPEN" and second.technician is None
    print(first.ticket_id, first.status, first.technician)
    print(second.ticket_id, second.status, second.technician)
