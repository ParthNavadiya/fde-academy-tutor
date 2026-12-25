import asyncio

import httpx
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field


class InvoiceData(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount_cents: int = Field(strict=True, ge=0, le=1000000000)
    memo: str = Field(strict=True, min_length=1, max_length=80)


class Invoice(InvoiceData):
    id: int


class MemoPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    memo: str = Field(strict=True, min_length=1, max_length=80)


def create_app():
    app = FastAPI()
    # Async routes perform these small in-memory operations without awaiting.
    # This is disposable, single-process teaching state, not production storage.
    invoices = {}
    next_id = 1

    def get_or_404(invoice_id):
        if invoice_id not in invoices:
            raise HTTPException(404, "Invoice not found")
        return invoices[invoice_id]

    @app.get("/invoices", response_model=list[Invoice])
    async def list_invoices():
        return [invoices[i] for i in sorted(invoices)]

    @app.get("/invoices/{invoice_id}", response_model=Invoice)
    async def get_invoice(invoice_id: int):
        return get_or_404(invoice_id)

    @app.post("/invoices", status_code=201, response_model=Invoice)
    async def create_invoice(body: InvoiceData, response: Response):
        nonlocal next_id
        invoice = Invoice(id=next_id, **body.model_dump())
        invoices[next_id] = invoice
        next_id += 1
        response.headers["Location"] = f"/invoices/{invoice.id}"
        return invoice

    @app.put("/invoices/{invoice_id}", response_model=Invoice)
    async def replace_invoice(invoice_id: int, body: InvoiceData):
        get_or_404(invoice_id)
        invoice = Invoice(id=invoice_id, **body.model_dump())
        invoices[invoice_id] = invoice
        return invoice

    @app.patch("/invoices/{invoice_id}", response_model=Invoice)
    async def update_memo(invoice_id: int, body: MemoPatch):
        old = get_or_404(invoice_id)
        invoice = Invoice(id=invoice_id, amount_cents=old.amount_cents, memo=body.memo)
        invoices[invoice_id] = invoice
        return invoice

    @app.delete("/invoices/{invoice_id}", status_code=204)
    async def delete_invoice(invoice_id: int):
        get_or_404(invoice_id)
        del invoices[invoice_id]
        return Response(status_code=204)

    return app


async def demo():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app()),
                                 base_url="http://test") as client:
        body = {"amount_cents": 5000, "memo": "Initial"}
        created = await client.post("/invoices", json=body)
        assert created.status_code == 201
        path = created.headers["location"]
        print("POST:", created.status_code, "| Location:", path)
        read = await client.get(path)
        assert read.json() == {"id": 1, **body}
        print("GET:", read.status_code, "|", read.json())
        replaced = await client.put(path, json={"amount_cents": 7000, "memo": "Corrected"})
        assert replaced.status_code == 200
        print("PUT:", replaced.status_code, "|", replaced.json())
        patched = await client.patch(path, json={"memo": "Reviewed"})
        assert patched.json() == {"id": 1, "amount_cents": 7000, "memo": "Reviewed"}
        print("PATCH:", patched.status_code, "|", patched.json())
        invalid = await client.put(path, json={"memo": "Missing amount"})
        assert invalid.status_code == 422
        print("invalid PUT:", invalid.status_code)
        deleted = await client.delete(path)
        assert deleted.status_code == 204 and deleted.content == b""
        print("DELETE:", deleted.status_code, "| body bytes:", len(deleted.content))
        print("GET missing:", (await client.get(path)).status_code)
        print("DELETE again:", (await client.delete(path)).status_code)
        assert (await client.get("/invoices")).json() == []
        print("final rows: 0")


if __name__ == "__main__":
    asyncio.run(demo())
