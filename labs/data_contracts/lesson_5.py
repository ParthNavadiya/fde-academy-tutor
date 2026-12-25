import json
from copy import deepcopy
from typing import Literal, Self
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator


class LineInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    sku: str = Field(min_length=1, max_length=64)
    quantity: int = Field(gt=0, le=10_000)
    unit_price_paise: int = Field(ge=0, le=100_000_000)

    @field_validator("sku")
    @classmethod
    def clean_sku(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("SKU cannot be blank")
        return cleaned


class InvoiceInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    invoice_id: int = Field(gt=0, le=2**63 - 1)
    currency: Literal["INR"]
    lines: list[LineInput] = Field(min_length=1, max_length=100)
    declared_total_paise: int = Field(ge=0, le=100_000_000_000_000)
    note: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def check_total(self) -> Self:
        calculated = sum(
            line.quantity * line.unit_price_paise for line in self.lines
        )
        if self.declared_total_paise != calculated:
            raise ValueError("declared total does not match line totals")
        return self


def sample_payload() -> dict:
    return {
        "invoice_id": 1,
        "currency": "INR",
        "lines": [
            {"sku": " A ", "quantity": 2, "unit_price_paise": 1500},
            {"sku": "B", "quantity": 1, "unit_price_paise": 2000},
        ],
        "declared_total_paise": 5000,
    }


def error_summary(error: ValidationError) -> str:
    # Do not echo raw input values in a customer-facing log.
    return "; ".join(
        (".".join(map(str, item["loc"])) or "<model>") + ": " + item["type"]
        for item in error.errors(include_input=False, include_url=False)
    )


if __name__ == "__main__":
    raw = sample_payload()
    invoice = InvoiceInput.model_validate(raw)
    print("accepted:", invoice.invoice_id, invoice.declared_total_paise, invoice.lines[0].sku)
    print("dump:", invoice.model_dump())
    print("json roundtrip:", InvoiceInput.model_validate_json(json.dumps(raw)) == invoice)
    for label in ("numeric string", "boolean", "extra status", "total mismatch", "empty lines", "blank SKU"):
        case = deepcopy(raw)
        if label == "numeric string":
            case["lines"][0]["quantity"] = "2"
        elif label == "boolean":
            case["lines"][0]["quantity"] = True
        elif label == "extra status":
            case["status"] = "approved"
        elif label == "total mismatch":
            case["declared_total_paise"] = 4999
        elif label == "empty lines":
            case["lines"] = []
        else:
            case["lines"][0]["sku"] = " "
        try:
            InvoiceInput.model_validate(case)
        except ValidationError as error:
            print(label + ":", error_summary(error))
