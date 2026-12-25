import asyncio
import re
from uuid import uuid4

import httpx
from fastapi import FastAPI, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


class InvoiceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount_cents: int = Field(strict=True, ge=0, le=1000000000)
    memo: str = Field(strict=True, min_length=1, max_length=80)


class InvoiceV1(InvoiceInput):
    id: int


class PageV1(BaseModel):
    items: list[InvoiceV1]
    total: int
    next_offset: int | None


class Amount(BaseModel):
    value_minor: int
    currency: str


class InvoiceV2(BaseModel):
    id: int
    amount: Amount
    memo: str


class PageMetadata(BaseModel):
    total: int
    next_offset: int | None


class PageV2(BaseModel):
    data: list[InvoiceV2]
    page: PageMetadata


def create_app():
    app = FastAPI()
    rows = [InvoiceV1(id=i, amount_cents=i * 1000, memo=f"Invoice {i}") for i in (1, 2, 3)]

    def problem(request, status, code, message):
        return JSONResponse(status_code=status, content={
            "error": {"code": code, "message": message,
                      "request_id": request.state.request_id}
        })

    @app.middleware("http")
    async def contract_headers(request: Request, call_next):
        supplied = request.headers.get("x-request-id", "")
        # A trace label, never an authentication credential.
        request.state.request_id = supplied if re.fullmatch(r"[A-Za-z0-9_-]{1,64}", supplied) else uuid4().hex
        if request.method == "POST" and request.url.path == "/v1/invoices":
            media = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
            if media != "application/json":
                response = problem(request, 415, "unsupported_media_type", "Use application/json")
            else:
                response = await call_next(request)
        else:
            response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        if any(error["type"] == "json_invalid" for error in exc.errors()):
            return problem(request, 400, "invalid_json", "Malformed JSON")
        return problem(request, 422, "invalid_request", "Request violates the contract")

    def page(offset, limit):
        # Insertion order is ascending ID in this single-process demo.
        items = rows[offset:offset+limit]
        end = offset + len(items)
        return items, end if end < len(rows) else None

    @app.get("/v1/invoices", response_model=PageV1)
    async def list_v1(offset: int = Query(0, ge=0), limit: int = Query(2, ge=1, le=50)):
        items, next_offset = page(offset, limit)
        return PageV1(items=items, total=len(rows), next_offset=next_offset)

    @app.get("/v2/invoices", response_model=PageV2)
    async def list_v2(offset: int = Query(0, ge=0), limit: int = Query(2, ge=1, le=50)):
        items, next_offset = page(offset, limit)
        return PageV2(data=[
            InvoiceV2(id=row.id, amount=Amount(value_minor=row.amount_cents, currency="USD"), memo=row.memo)
            for row in items
        ], page=PageMetadata(total=len(rows), next_offset=next_offset))

    @app.get("/v1/invoices/{invoice_id}", response_model=InvoiceV1)
    async def detail(request: Request, invoice_id: int):
        row = next((row for row in rows if row.id == invoice_id), None)
        if row is None:
            return problem(request, 404, "not_found", "Invoice not found")
        return row

    @app.post("/v1/invoices", response_model=InvoiceV1, status_code=201)
    async def create(body: InvoiceInput, response: Response):
        row = InvoiceV1(id=len(rows)+1, **body.model_dump())
        rows.append(row)
        response.headers["Location"] = f"/v1/invoices/{row.id}"
        return row

    return app


async def demo():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app()),
                                 base_url="http://test",
                                 headers={"X-Request-ID":"req-123","Accept":"application/json"}) as client:
        first = await client.get("/v1/invoices", params={"offset":0,"limit":2})
        data = first.json()
        print("v1 ids:", [row["id"] for row in data["items"]], "| next:", data["next_offset"])
        second = (await client.get("/v1/invoices", params={"offset":2,"limit":2})).json()
        print("v1 next ids:", [row["id"] for row in second["items"]], "| next:", second["next_offset"])
        newer = (await client.get("/v2/invoices")).json()
        print("v2 first amount:", newer["data"][0]["amount"])
        print("request-id:", first.headers["x-request-id"])
        for kwargs in (
            {"content": "not json", "headers":{"Content-Type":"text/plain"}},
            {"content": "{", "headers":{"Content-Type":"application/json"}},
            {"json":{"amount_cents":"5000","memo":"Invalid"}},
        ):
            response = await client.post("/v1/invoices", **kwargs)
            print("error:", response.status_code, "|", response.json()["error"]["code"])
        created = await client.post("/v1/invoices", json={"amount_cents":5000,"memo":"New"})
        assert created.status_code == 201
        print("created:", created.status_code, "| Location:", created.headers["location"])
        assert (await client.get(created.headers["location"])).json() == created.json()
        print("total:", (await client.get("/v1/invoices")).json()["total"])


if __name__ == "__main__":
    asyncio.run(demo())
