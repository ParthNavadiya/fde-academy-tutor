import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from labs.invoice_review.__main__ import sample
from labs.invoice_review.api import create_app
from labs.invoice_review.domain import Invoice, Review
from labs.invoice_review.ingest import MAX_BYTES, iter_invoices, load_invoice
from labs.invoice_review.providers import FakeAdviser, OllamaAdviser
from labs.invoice_review.rules import check_invoice
from labs.invoice_review.service import ReviewService, TenantDenied
from labs.invoice_review.store import Conflict, ReviewStore, fingerprint


def payload():
    return sample().model_dump()


@pytest.mark.parametrize("change", [
    {"lines": []}, {"lines": [{"quantity": True, "unit_paise": 2500}]},
    {"lines": [{"quantity": "3", "unit_paise": 2500}]},
    {"declared_paise": -1}, {"currency": "USD"}, {"extra": "unknown"},
])
def test_strict_input(change):
    with pytest.raises(ValidationError):
        Invoice.model_validate(payload() | change)


@pytest.mark.parametrize("total,declared,flags", [
    (7500, 7500, []), (7500, 7400, ["total_mismatch"]),
    (99999, 99999, []), (100000, 100000, ["large_total"]),
    (100000, 1, ["total_mismatch", "large_total"]),
])
def test_arithmetic_boundaries(total, declared, flags):
    invoice = Invoice.model_validate(payload() | {
        "lines": [{"quantity": 1, "unit_paise": total}], "declared_paise": declared})
    facts = check_invoice(invoice)
    assert facts.calculated_paise == total
    assert facts.flags == flags


def test_import_and_generator(tmp_path):
    path = tmp_path / "sample.json"
    path.write_text(sample().model_dump_json())
    assert load_invoice(path) == sample()
    batch = tmp_path / "batch.jsonl"
    batch.write_text(sample().model_dump_json() + "\n\n" + sample("INV-2").model_dump_json() + "\n")
    assert [invoice.invoice_id for invoice in iter_invoices(batch)] == ["INV-101", "INV-2"]


def test_import_limits(tmp_path):
    path = tmp_path / "big.json"
    path.write_bytes(b"x" * (MAX_BYTES + 1))
    with pytest.raises(ValueError, match="limit"):
        load_invoice(path)
    with pytest.raises(ValueError, match="limit"):
        list(iter_invoices(path))
    path.write_text((sample().model_dump_json() + "\n") * 101)
    with pytest.raises(ValueError, match="limit"):
        list(iter_invoices(path))


@pytest.fixture
def store(tmp_path):
    return ReviewStore(tmp_path / "review.sqlite3")


def result(invoice):
    return Review(tenant=invoice.tenant, invoice_id=invoice.invoice_id,
                  status="suggested", calculated_paise=7500, flags=[],
                  provider_status="ok", summary="Synthetic")


def test_persistence_and_fingerprint(store):
    invoice = sample()
    assert store.save(invoice, result(invoice)) == result(invoice)
    reopened = ReviewStore(store.path)
    assert reopened.get("a", "INV-101", fingerprint(invoice)) == result(invoice)
    assert reopened.get("b", "INV-101") is None
    assert reopened.count() == 1
    assert fingerprint(invoice) == fingerprint(Invoice.model_validate_json(invoice.model_dump_json()))


def test_conflicting_payload(store):
    invoice = sample()
    store.save(invoice, result(invoice))
    changed = sample(declared=7400)
    with pytest.raises(Conflict):
        store.get("a", "INV-101", fingerprint(changed))
    with pytest.raises(Conflict):
        store.save(changed, result(changed))
    assert store.count() == 1


def test_atomic_duplicate_insert(store):
    invoice = sample()
    with ThreadPoolExecutor(max_workers=2) as pool:
        records = list(pool.map(lambda _: store.save(invoice, result(invoice)), range(2)))
    assert records[0] == records[1]
    assert store.count() == 1


def test_tenant_scoped_key(store):
    a = sample()
    b = Invoice.model_validate(payload() | {"tenant": "b"})
    store.save(a, result(a))
    store.save(b, result(b))
    assert store.count() == 2
    assert store.get("b", "INV-101").tenant == "b"
    with pytest.raises(ValueError):
        store.save(a, result(b))


@pytest.mark.asyncio
async def test_skip_blocked_and_denied(store):
    model = AsyncMock()
    service = ReviewService(store, model)
    with pytest.raises(TenantDenied):
        await service.review("b", sample())
    review = await service.review("a", sample(declared=7400))
    assert review.status == "review_required"
    assert review.provider_status == "skipped"
    model.propose.assert_not_called()
    assert store.count() == 1


@pytest.mark.asyncio
async def test_dedup_and_conflict_before_model(store):
    model = AsyncMock()
    model.propose.return_value = {"risk": "normal", "summary": "Synthetic"}
    service = ReviewService(store, model)
    first, second = await asyncio.gather(
        service.review("a", sample()), service.review("a", sample())
    )
    assert first == second
    assert first.status == "suggested"
    model.propose.assert_awaited_once()
    with pytest.raises(Conflict):
        await service.review("a", sample(declared=7400))
    assert model.propose.await_count == 1
    assert store.count() == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("raw,expected,provider_status", [
    ({"risk": "normal", "summary": "Routine"}, "suggested", "ok"),
    ({"risk": "suspicious", "summary": "Check"}, "review_required", "ok"),
    ({"risk": "approved", "summary": "Bad"}, "review_required", "failed"),
    ({"risk": "normal", "summary": "Routine", "pay": True}, "review_required", "failed"),
])
async def test_model_contract(store, raw, expected, provider_status):
    model = AsyncMock()
    model.propose.return_value = raw
    review = await ReviewService(store, model).review("a", sample())
    assert (review.status, review.provider_status) == (expected, provider_status)
    assert store.count() == 1


@pytest.mark.asyncio
async def test_provider_timeout(store):
    model = AsyncMock()
    cleaned = []

    async def blocked(*args):
        try:
            await asyncio.Event().wait()
        finally:
            cleaned.append(True)

    model.propose.side_effect = blocked
    review = await ReviewService(store, model, timeout=0.01).review("a", sample())
    assert review.status == "review_required"
    assert review.flags == ["provider_failure"]
    assert cleaned == [True]
    assert store.count() == 1


@pytest.mark.asyncio
async def test_cancel_propagates(store):
    started, cleaned = asyncio.Event(), asyncio.Event()
    model = AsyncMock()

    async def blocked(*args):
        started.set()
        try:
            await asyncio.Event().wait()
        finally:
            cleaned.set()

    model.propose.side_effect = blocked
    task = asyncio.create_task(ReviewService(store, model).review("a", sample()))
    await started.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert cleaned.is_set()
    assert store.count() == 0


@pytest.mark.asyncio
async def test_concurrency_bound(store):
    model = AsyncMock()
    active = peak = 0
    both_started = asyncio.Event()

    async def propose(*args):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        if active == 2:
            both_started.set()
        try:
            await both_started.wait()
            await asyncio.sleep(0)
            return {"risk": "normal", "summary": "Synthetic"}
        finally:
            active -= 1

    model.propose.side_effect = propose
    service = ReviewService(store, model, concurrency=2)
    reviews = await asyncio.gather(*(service.review("a", sample(f"INV-{i}")) for i in range(4)))
    assert peak == 2
    assert all(review.status == "suggested" for review in reviews)
    assert store.count() == 4


@pytest.mark.asyncio
async def test_ollama_request_shape():
    def response(request):
        raw = json.loads(request.content)
        assert str(request.url) == "http://127.0.0.1:11434/api/chat"
        assert raw["model"] == "demo-local"
        assert raw["stream"] is False
        assert raw["format"]["properties"]["risk"]["enum"] == ["normal", "suspicious"]
        user = json.loads(raw["messages"][1]["content"])
        assert set(user) == {"facts", "note"}
        return httpx.Response(200, json={"done": True, "message": {
            "role": "assistant", "content": '{"risk":"normal","summary":"Synthetic"}'}})

    model = OllamaAdviser("demo-local", transport=httpx.MockTransport(response))
    assert await model.propose(check_invoice(sample()), "routine") == {
        "risk": "normal", "summary": "Synthetic"}


@pytest.mark.asyncio
async def test_ollama_incomplete_response():
    model = OllamaAdviser("demo-local", transport=httpx.MockTransport(
        lambda request: httpx.Response(200, json={"done": False})))
    with pytest.raises(ValueError):
        await model.propose(check_invoice(sample()), "routine")


def test_cloud_model_rejected():
    with pytest.raises(ValueError):
        OllamaAdviser("example:cloud")


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "api.sqlite3")) as client:
        yield client


A = {"X-Demo-Token": "demo-a"}
B = {"X-Demo-Token": "demo-b"}


def test_api_roundtrip(client):
    response = client.post("/review", json=payload(), headers=A)
    assert response.status_code == 200
    assert response.json()["status"] == "suggested"
    assert client.post("/review", json=payload(), headers=A).json() == response.json()
    assert client.get("/reviews/INV-101", headers=A).json() == response.json()
    assert client.get("/reviews/INV-101", headers=B).status_code == 404


@pytest.mark.parametrize("data,headers,status", [
    (payload(), {}, 401), (payload(), B, 403),
    (payload() | {"declared_paise": "7500"}, A, 422),
])
def test_rejected_before_model(tmp_path, data, headers, status):
    model = AsyncMock()
    with TestClient(create_app(tmp_path / "denied.sqlite3", model)) as client:
        assert client.post("/review", json=data, headers=headers).status_code == status
    model.propose.assert_not_called()


def test_api_conflict(client):
    assert client.post("/review", json=payload(), headers=A).status_code == 200
    assert client.post("/review", json=payload() | {"declared_paise": 7400}, headers=A).status_code == 409


def test_sse_persisted_result(client):
    client.post("/review", json=payload(), headers=A)
    response = client.get("/reviews/INV-101/events", headers=A)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    parts = response.text.strip().split("\n\n")
    assert len(parts) == 2
    assert parts[0].startswith("event: review\ndata: ")
    assert json.loads(parts[0].split("data: ", 1)[1])["invoice_id"] == "INV-101"
    assert parts[1] == 'event: done\ndata: {"complete":true}'
    assert client.get("/reviews/INV-101/events", headers=B).status_code == 404
    assert client.get("/reviews/INV-101/events").status_code == 401
