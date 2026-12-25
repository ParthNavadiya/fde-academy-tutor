from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator


class InvalidInvoice(ValueError):
    pass


class ApprovalConflict(RuntimeError):
    pass


class InvoiceInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    invoice_id: str = Field(pattern=r"^INV-[0-9]{1,8}$")
    quantity: int = Field(ge=1, le=1000)
    unit_price_cents: int = Field(ge=1, le=1000000)
    total_cents: int = Field(ge=1, le=1000000000)
    status: Literal["draft", "approved", "sent"]

    @model_validator(mode="after")
    def correct_total(self):
        if self.total_cents != self.quantity * self.unit_price_cents:
            raise ValueError("invoice total does not match line items")
        return self


@dataclass(frozen=True)
class ApprovalDecision:
    invoice_id: str
    next_status: str


def validate_invoice(raw: object) -> InvoiceInput:
    if not isinstance(raw, dict):
        raise InvalidInvoice("invoice must be an object")
    try:
        return InvoiceInput.model_validate(raw)
    except ValidationError as exc:
        raise InvalidInvoice("invoice validation failed") from exc


def approve(invoice: InvoiceInput) -> ApprovalDecision:
    # This is a proposed state transition, not a payment or database mutation.
    if invoice.status != "draft":
        raise ApprovalConflict("only draft invoices may be approved")
    return ApprovalDecision(invoice.invoice_id, "approved")


def boundary(raw: object) -> tuple[int, str]:
    try:
        invoice = validate_invoice(raw)
        decision = approve(invoice)
    except InvalidInvoice:
        return 422, "correct invoice fields"
    except ApprovalConflict:
        return 409, "invoice cannot be approved in its current state"
    return 200, decision.next_status


if __name__ == "__main__":
    valid = {
        "invoice_id": "INV-1", "quantity": 2, "unit_price_cents": 500,
        "total_cents": 1000, "status": "draft"
    }
    for raw in [valid, {**valid, "quantity": "2"},
                {**valid, "total_cents": 900}, {**valid, "status": "sent"}]:
        print(*boundary(raw))
    try:
        validate_invoice({**valid, "quantity": True})
    except InvalidInvoice as exc:
        print("cause:", type(exc.__cause__).__name__)
