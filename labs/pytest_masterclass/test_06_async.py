import asyncio
from unittest.mock import AsyncMock
import httpx
import pytest
from fastapi import FastAPI


async def fetch_title(source, ticket_id):
    data = await source.fetch(ticket_id)
    return data["title"]


@pytest.mark.asyncio
async def test_async_dependency():
    source = AsyncMock()
    source.fetch.return_value = {"title": "Server down"}
    assert await fetch_title(source, 101) == "Server down"
    source.fetch.assert_awaited_once_with(101)


@pytest.mark.asyncio
async def test_timeout_cleanup():
    cleaned = []

    async def blocked():
        try:
            await asyncio.Event().wait()
        finally:
            cleaned.append(True)

    with pytest.raises(TimeoutError):
        async with asyncio.timeout(0):
            await blocked()

    assert cleaned == [True]


@pytest.mark.asyncio
async def test_asgi_request():
    app = FastAPI()

    @app.get("/health")
    async def health():
        return {"ok": True}

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"ok": True}
