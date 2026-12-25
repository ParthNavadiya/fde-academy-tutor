import re
from dataclasses import dataclass


class KeyConflict(ValueError):
    pass


@dataclass(frozen=True)
class Receipt:
    invoice_id: str
    amount_cents: int
    receipt_id: str


def validate(tenant, key, invoice_id, amount_cents):
    for value in (tenant, key, invoice_id):
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value):
            raise ValueError("invalid identifier")
    if type(amount_cents) is not int or not 1 <= amount_cents <= 1000000000:
        raise ValueError("invalid integer amount")


class MemoryGateway:
    """Sequential teaching model; not concurrency safe or durable."""
    def __init__(self):
        self.receipts = {}
        self.effects = 0

    def submit(self, tenant, key, invoice_id, amount_cents, *, lose_response=False):
        validate(tenant, key, invoice_id, amount_cents)
        scope = (tenant, key)
        old = self.receipts.get(scope)
        if old is not None:
            if (old.invoice_id, old.amount_cents) != (invoice_id, amount_cents):
                raise KeyConflict("key already used for different request")
            return old
        receipt = Receipt(invoice_id, amount_cents, f"receipt:{tenant}:{key}")
        self.receipts[scope] = receipt
        self.effects += 1
        if lose_response:
            raise TimeoutError("acknowledgement lost")
        return receipt


if __name__ == "__main__":
    gateway = MemoryGateway()
    try:
        gateway.submit("a", "op-1", "INV-1", 1000, lose_response=True)
    except TimeoutError:
        print("lost acknowledgement | effects:", gateway.effects)
    receipt = gateway.submit("a", "op-1", "INV-1", 1000)
    print("replay:", receipt.receipt_id, "| effects:", gateway.effects)
    try:
        gateway.submit("a", "op-1", "INV-1", 2000)
    except KeyConflict:
        print("changed request rejected | effects:", gateway.effects)
    gateway.submit("b", "op-1", "INV-1", 1000)
    print("other tenant | effects:", gateway.effects)
