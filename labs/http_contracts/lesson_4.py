import asyncio
import re

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


# An entity tag can contain a comma INSIDE its quoted opaque value.
# This teaching parser supports wildcard, strong/weak tags, and tag lists.
ENTITY_TAG = re.compile(r'(?:W/)?"[\x21\x23-\x7e\x80-\xff]*"')


def parse_tags(value):
    value = value.strip(" \t")
    if value == "*":
        return ["*"]
    if len(value) > 4096:
        raise ValueError("header too long")
    tags = []
    pos = 0
    while pos < len(value):
        # Tolerate empty list members and optional whitespace.
        while pos < len(value) and value[pos] in " \t,":
            pos += 1
        if pos == len(value):
            break
        match = ENTITY_TAG.match(value, pos)
        if not match:
            raise ValueError("invalid entity tag")
        tags.append(match.group())
        pos = match.end()
        while pos < len(value) and value[pos] in " \t":
            pos += 1
        if pos < len(value) and value[pos] != ",":
            raise ValueError("invalid entity tag list")
    if not tags:
        raise ValueError("empty entity tag list")
    return tags


def strong_match(tags, current):
    return "*" in tags or current in tags  # current is always strong in this lab


def weak_match(tags, current):
    return "*" in tags or any(tag.removeprefix("W/") == current.removeprefix("W/") for tag in tags)


class InvoiceData(BaseModel):
    model_config = ConfigDict(extra="forbid")
    memo: str = Field(strict=True, min_length=1, max_length=80)


def create_app():
    app = FastAPI()
    # One fixed resource, one representation, version lifetime = app lifetime.
    # Async handlers do not await between checking and updating this demo state.
    state = {"id": 1, "memo": "Initial", "version": 1}

    def etag():
        return f'"v{state["version"]}"'

    def error(status, code):
        return JSONResponse(status_code=status, content={"error":{"code":code}},
                            headers={"Cache-Control":"no-store"})

    def header(request, name):
        values = request.headers.getlist(name)
        return ",".join(values) if values else None

    @app.get("/invoices/1")
    async def read(request: Request):
        current = etag()
        # If-Match is evaluated before If-None-Match when both are supplied.
        try:
            match = header(request, "if-match")
            if match is not None and not strong_match(parse_tags(match), current):
                return error(412, "precondition_failed")
            none = header(request, "if-none-match")
            if none is not None and weak_match(parse_tags(none), current):
                return Response(status_code=304, headers={"ETag":current})
        except ValueError:
            return error(400, "invalid_etag")
        return JSONResponse(dict(state), headers={"ETag":current})

    @app.put("/invoices/1")
    async def replace(request: Request, body: InvoiceData):
        current = etag()
        match = header(request, "if-match")
        if match is None:
            return error(428, "if_match_required")
        try:
            if not strong_match(parse_tags(match), current):
                return error(412, "precondition_failed")
            none = header(request, "if-none-match")
            if none is not None and weak_match(parse_tags(none), current):
                return error(412, "precondition_failed")
        except ValueError:
            return error(400, "invalid_etag")
        if state["memo"] != body.memo:
            state["memo"] = body.memo
            state["version"] += 1
        # RFC 9110 restricts validators on successful PUT when the submitted
        # representation was transformed. This endpoint returns a transformed
        # resource (adds id/version), so obtain the next ETag with GET.
        return JSONResponse(dict(state))

    return app


async def demo():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app()),
                                 base_url="http://test") as client:
        path = "/invoices/1"
        a = await client.get(path)
        b = await client.get(path)
        tag = a.headers["etag"]
        assert b.headers["etag"] == tag
        print("both clients read:", tag)
        cached = await client.get(path, headers={"If-None-Match":tag})
        print("conditional GET:", cached.status_code, "| body bytes:", len(cached.content))
        missing = await client.put(path, json={"memo":"A"})
        print("missing If-Match:", missing.status_code)
        updated = await client.put(path, headers={"If-Match":tag}, json={"memo":"A"})
        assert updated.status_code == 200
        current = await client.get(path)
        print("A update:", updated.status_code, "| new GET ETag:", current.headers["etag"])
        stale = await client.put(path, headers={"If-Match":tag}, json={"memo":"B"})
        assert stale.status_code == 412
        print("B stale update:", stale.status_code)
        retry = await client.put(path, headers={"If-Match":current.headers["etag"]}, json={"memo":"A"})
        assert retry.status_code == 200
        print("same desired state:", retry.status_code, "| version:", retry.json()["version"])
        final = await client.get(path)
        print("final memo:", final.json()["memo"], "| ETag:", final.headers["etag"])


if __name__ == "__main__":
    asyncio.run(demo())
