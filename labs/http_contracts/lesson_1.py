import httpx


def invoice_service(request):
    """A deterministic fake HTTP service; no socket or real ERP."""
    if request.method != "GET" or request.url.path != "/v1/invoices/42":
        return httpx.Response(404, json={"error": {"code": "not_found"}})
    if request.url.params.get("include") != "summary":
        return httpx.Response(400, json={"error": {"code": "invalid_query"}})
    return httpx.Response(
        200,
        headers={"X-Request-ID": "req-101"},
        json={"id": 42, "amount_cents": 5000, "status": "review"},
    )


def timeout_service(request):
    raise httpx.ReadTimeout("simulated network timeout", request=request)


def demo():
    with httpx.Client(transport=httpx.MockTransport(invoice_service),
                      base_url="https://erp.example") as client:
        request = client.build_request(
            "GET", "/v1/invoices/42",
            params={"include": "summary"},
            headers={"Accept": "application/json"},
        )
        print("method:", request.method)
        print("path:", request.url.path, "| query:", request.url.query.decode())
        print("accept:", request.headers["accept"], "| body bytes:", len(request.content))
        response = client.send(request)
        response.raise_for_status()
        print("status:", response.status_code)
        print("content-type:", response.headers["content-type"])
        print("request-id:", response.headers["x-request-id"])
        print("body:", response.json())
        missing = client.get("/v1/invoices/999")
        try:
            missing.raise_for_status()
        except httpx.HTTPStatusError as error:
            print("HTTP error:", error.response.status_code, missing.json()["error"]["code"])
    with httpx.Client(transport=httpx.MockTransport(timeout_service),
                      base_url="https://erp.example") as client:
        try:
            client.get("/v1/invoices/42")
        except httpx.ReadTimeout:
            print("transport error: ReadTimeout | no HTTP response")


if __name__ == "__main__":
    demo()
