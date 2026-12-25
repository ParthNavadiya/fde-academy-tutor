import os
from unittest.mock import Mock
import pytest


def lookup_total(gateway, order_id):
    try:
        order = gateway.fetch(order_id)
    except TimeoutError:
        return {"status": "review_required", "total": None}
    if order["id"] != order_id:
        raise ValueError("order ID mismatch")
    return {"status": "ok", "total": order["total"]}


class FakeGateway:
    def fetch(self, order_id):
        return {"id": order_id, "total": 7500}


def test_fake_gateway():
    assert lookup_total(FakeGateway(), 101) == {"status": "ok", "total": 7500}


def test_provider_timeout():
    gateway = Mock(spec=FakeGateway)
    gateway.fetch.side_effect = TimeoutError("offline")
    assert lookup_total(gateway, 101) == {"status": "review_required", "total": None}
    gateway.fetch.assert_called_once_with(101)


def test_wrong_order():
    gateway = Mock(spec=FakeGateway)
    gateway.fetch.return_value = {"id": 999, "total": 7500}
    with pytest.raises(ValueError, match="order ID mismatch"):
        lookup_total(gateway, 101)


def test_config(monkeypatch):
    monkeypatch.setenv("CRM_MODE", "fake")
    assert os.environ["CRM_MODE"] == "fake"
