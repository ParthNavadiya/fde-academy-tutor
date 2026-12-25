from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Identifier = Annotated[str, StringConstraints(min_length=1, max_length=64,
                                               pattern=r"^[A-Za-z0-9_-]+$")]


class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Line(StrictModel):
    quantity: int = Field(gt=0, le=1000)
    unit_paise: int = Field(ge=0, le=1_000_000)


class Invoice(StrictModel):
    tenant: Identifier
    invoice_id: Identifier
    currency: Literal["INR"]
    lines: list[Line] = Field(min_length=1, max_length=100)
    declared_paise: int = Field(ge=0, le=100_000_000_000)
    note: str = Field(default="", max_length=400)


class Facts(StrictModel):
    calculated_paise: int
    declared_paise: int
    flags: list[str]


class Proposal(StrictModel):
    risk: Literal["normal", "suspicious"]
    summary: str = Field(min_length=1, max_length=240)


class Review(StrictModel):
    tenant: Identifier
    invoice_id: Identifier
    status: Literal["suggested", "review_required"]
    calculated_paise: int
    flags: list[str]
    provider_status: Literal["ok", "skipped", "failed"]
    summary: str
