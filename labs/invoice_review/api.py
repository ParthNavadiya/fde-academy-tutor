import asyncio
import sqlite3
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from .domain import Invoice, Review
from .providers import FakeAdviser
from .service import ReviewService, TenantDenied
from .store import Conflict, ReviewStore


def demo_tenant(x_demo_token: str | None = Header(default=None)) -> str:
    # Fixed demonstration identities, NOT production authentication.
    tenant = {"demo-a": "a", "demo-b": "b"}.get(x_demo_token)
    if tenant is None:
        raise HTTPException(401, "Demo identity required")
    return tenant


async def review_events(result: Review):
    # Stream an already persisted result; not live model-token streaming.
    yield "event: review\ndata: " + result.model_dump_json() + "\n\n"
    await asyncio.sleep(0)
    yield 'event: done\ndata: {"complete":true}\n\n'


def create_app(path: Path, adviser=None, timeout=3.0) -> FastAPI:
    store = ReviewStore(path)
    service = ReviewService(store, adviser if adviser is not None else FakeAdviser(), timeout)
    app = FastAPI(title="Invoice Review Lab")

    @app.post("/review", response_model=Review)
    async def review(invoice: Invoice, tenant: str = Depends(demo_tenant)):
        try:
            return await service.review(tenant, invoice)
        except TenantDenied:
            raise HTTPException(403, "Invoice tenant mismatch")
        except Conflict:
            raise HTTPException(409, "Invoice ID already used with different content")
        except sqlite3.Error:
            raise HTTPException(503, "Review storage unavailable")

    async def lookup(invoice_id: str, tenant: str):
        try:
            result = await asyncio.to_thread(store.get, tenant, invoice_id)
        except sqlite3.Error:
            raise HTTPException(503, "Review storage unavailable")
        if result is None:
            raise HTTPException(404, "Review not found")
        return result

    @app.get("/reviews/{invoice_id}", response_model=Review)
    async def get_review(invoice_id: str, tenant: str = Depends(demo_tenant)):
        return await lookup(invoice_id, tenant)

    @app.get("/reviews/{invoice_id}/events")
    async def events(invoice_id: str, tenant: str = Depends(demo_tenant)):
        result = await lookup(invoice_id, tenant)
        return StreamingResponse(review_events(result),
                                 media_type="text/event-stream",
                                 headers={"Cache-Control": "no-store"})

    return app
