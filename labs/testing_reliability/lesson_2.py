from unittest.mock import Mock


class InvoiceGateway:
    def fetch(self, invoice_id):
        raise NotImplementedError


def lookup_invoice(gateway, invoice_id):
    if not isinstance(invoice_id, str) or not invoice_id.strip():
        raise ValueError("invoice ID required")
    try:
        invoice = gateway.fetch(invoice_id)
    except TimeoutError:
        return {"status": "review_required", "total": None}
    if invoice["id"] != invoice_id:
        raise ValueError("invoice ID mismatch")
    total = invoice["total_cents"]
    if type(total) is not int or total < 0:
        raise ValueError("invalid total")
    return {"status": "ok", "total": total}


def test_success():
    gateway = Mock(spec_set=InvoiceGateway)
    gateway.fetch.return_value = {"id": "INV-1", "total_cents": 5000}
    assert lookup_invoice(gateway, "INV-1") == {"status": "ok", "total": 5000}
    gateway.fetch.assert_called_once_with("INV-1")


def test_timeout():
    gateway = Mock(spec_set=InvoiceGateway)
    gateway.fetch.side_effect = TimeoutError("provider offline")
    assert lookup_invoice(gateway, "INV-1") == {
        "status": "review_required", "total": None
    }
    gateway.fetch.assert_called_once_with("INV-1")


def test_invalid_skips_gateway():
    gateway = Mock(spec_set=InvoiceGateway)
    try:
        lookup_invoice(gateway, "")
    except ValueError as error:
        assert str(error) == "invoice ID required"
    else:
        raise AssertionError("expected validation failure")
    gateway.fetch.assert_not_called()


if __name__ == "__main__":
    for test in (test_success, test_timeout, test_invalid_skips_gateway):
        test()
        print(f"PASS {test.__name__}")
    print("3 tests passed; no real provider calls")
