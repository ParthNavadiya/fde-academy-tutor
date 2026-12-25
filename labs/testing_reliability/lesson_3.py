import asyncio
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field


class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    invoice_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    amount_cents: int = Field(strict=True, ge=0, le=1000000000)


def create_app(path):
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id TEXT PRIMARY KEY,
                amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0)
            )
        """)
    app = FastAPI()

    @app.post("/invoices", status_code=201, response_model=Invoice)
    def create_invoice(body: Invoice):
        try:
            with closing(sqlite3.connect(path)) as conn, conn:
                conn.execute("INSERT INTO invoices VALUES (?, ?)",
                             (body.invoice_id, body.amount_cents))
        except sqlite3.IntegrityError as error:
            # Validated body; only duplicate key is expected here.
            if error.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY:
                raise
            raise HTTPException(status_code=409, detail="Invoice already exists")
        return body

    @app.get("/invoices/{invoice_id}", response_model=Invoice)
    def get_invoice(invoice_id: str):
        with closing(sqlite3.connect(path)) as conn:
            row = conn.execute("SELECT amount_cents FROM invoices WHERE invoice_id=?",
                               (invoice_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Invoice not found")
        return Invoice(invoice_id=invoice_id, amount_cents=row[0])

    return app


async def run_integration(path):
    app = create_app(path)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        body = {"invoice_id": "INV-1", "amount_cents": 5000}
        response = await client.post("/invoices", json=body)
        assert response.status_code == 201
        assert response.json() == body
        print("PASS create: 201 and response contract")
        response = await client.get("/invoices/INV-1")
        assert response.status_code == 200 and response.json() == body
        print("PASS persisted read: 200")
        response = await client.post("/invoices", json={**body, "amount_cents": 9999})
        assert response.status_code == 409
        assert response.json() == {"detail": "Invoice already exists"}
        print("PASS duplicate: 409")
        response = await client.post("/invoices", json={"invoice_id": "INV-2", "amount_cents": "5000"})
        assert response.status_code == 422
        print("PASS invalid type: 422")
        assert (await client.get("/invoices/missing")).status_code == 404
        print("PASS missing row: 404")
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("SELECT * FROM invoices").fetchall() == [("INV-1", 5000)]
    print("PASS regression: original amount unchanged; rows=1")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        asyncio.run(run_integration(Path(folder) / "integration.sqlite3"))
