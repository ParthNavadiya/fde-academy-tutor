import asyncio
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest

from . import lesson_1 as one, lesson_2 as two, lesson_3 as three, lesson_4 as four, lesson_5 as five


@pytest.mark.parametrize("quantity,price,expected", [
    (1, 0, "standard_review"), (1, 4999, "standard_review"),
    (2, 2499, "standard_review"), (1, 5000, "finance_review"),
    (2, 2500, "finance_review"), (1, 5001, "finance_review"),
    (100, 100, "finance_review"),
])
def test_boundary(quantity, price, expected):
    assert one.approval_route(quantity, price) == expected


@pytest.mark.parametrize("quantity,price", [
    (0, 5000), (-1, 5000), (True, 5000), ("2", 5000), (1.5, 5000),
    (1, -1), (1, False), (1, "5000"), (1, 5000.0),
])
def test_invalid_route_inputs(quantity, price):
    with pytest.raises(ValueError):
        one.approval_route(quantity, price)


def test_boundary_regression_detects_mutation(monkeypatch):
    def buggy(quantity, unit_cents):
        return "finance_review" if quantity * unit_cents > 5000 else "standard_review"
    monkeypatch.setattr(one, "approval_route", buggy)
    with pytest.raises(AssertionError):
        one.test_exact_threshold_regression()


@pytest.mark.parametrize("total", [0, 4999, 5000])
def test_valid_gateway(total):
    gateway = Mock(spec_set=two.InvoiceGateway)
    gateway.fetch.return_value = {"id":"I", "total_cents":total}
    assert two.lookup_invoice(gateway, "I") == {"status":"ok","total":total}
    gateway.fetch.assert_called_once_with("I")


@pytest.mark.parametrize("payload", [
    {"id":"OTHER","total_cents":5}, {"id":"I","total_cents":-1},
    {"id":"I","total_cents":True}, {"id":"I","total_cents":"5000"},
])
def test_invalid_gateway_data(payload):
    gateway = Mock(spec_set=two.InvoiceGateway)
    gateway.fetch.return_value = payload
    with pytest.raises(ValueError):
        two.lookup_invoice(gateway, "I")
    gateway.fetch.assert_called_once_with("I")


@pytest.mark.parametrize("invalid", ["", "  ", None, 5])
def test_invalid_id_before_gateway(invalid):
    gateway = Mock(spec_set=two.InvoiceGateway)
    with pytest.raises(ValueError):
        two.lookup_invoice(gateway, invalid)
    gateway.fetch.assert_not_called()


def test_gateway_timeout_and_unexpected():
    two.test_timeout()
    gateway = Mock(spec_set=two.InvoiceGateway)
    gateway.fetch.side_effect = RuntimeError("unexpected")
    with pytest.raises(RuntimeError, match="unexpected"):
        two.lookup_invoice(gateway, "I")
    gateway.fetch.assert_called_once_with("I")


def test_mock_spec_restricts_attributes():
    gateway = Mock(spec_set=two.InvoiceGateway)
    with pytest.raises(AttributeError):
        gateway.fecth("I")


def database_rows(path):
    with closing(sqlite3.connect(path)) as conn:
        return conn.execute("SELECT * FROM invoices ORDER BY invoice_id").fetchall()


@pytest.mark.parametrize("amount", [0, 1, 5000, 1000000000])
def test_integration_valid_and_restart(tmp_path, amount):
    path = tmp_path / "test.sqlite3"
    body = {"invoice_id":"INV-1","amount_cents":amount}

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=three.create_app(path)), base_url="http://test") as client:
            response = await client.post("/invoices", json=body)
            assert response.status_code == 201 and response.json() == body
        # A new app and connection read the same persisted data.
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=three.create_app(path)), base_url="http://test") as client:
            response = await client.get("/invoices/INV-1")
            assert response.status_code == 200 and response.json() == body
    asyncio.run(run())
    assert database_rows(path) == [("INV-1", amount)]


@pytest.mark.parametrize("body", [
    {"invoice_id":"INV-1","amount_cents":-1},
    {"invoice_id":"INV-1","amount_cents":"5000"},
    {"invoice_id":"INV-1","amount_cents":True},
    {"invoice_id":"INV-1","amount_cents":1.5},
    {"invoice_id":"INV-1","amount_cents":1000000001},
    {"invoice_id":"","amount_cents":1},
    {"invoice_id":"invalid id","amount_cents":1},
    {"invoice_id":"I","amount_cents":1,"extra":True},
    {"invoice_id":"I"},
])
def test_integration_validation_no_write(tmp_path, body):
    path = tmp_path / "bad.sqlite3"

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=three.create_app(path)), base_url="http://test") as client:
            assert (await client.post("/invoices", json=body)).status_code == 422
    asyncio.run(run())
    assert database_rows(path) == []


def test_duplicate_regression_and_invalid_contract(tmp_path):
    path = tmp_path / "duplicate.sqlite3"
    asyncio.run(three.run_integration(path))
    assert database_rows(path) == [("INV-1", 5000)]


def test_concurrent_duplicate_constraint(tmp_path):
    path = tmp_path / "concurrent.sqlite3"

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=three.create_app(path)), base_url="http://test") as client:
            responses = await asyncio.gather(
                client.post("/invoices", json={"invoice_id":"I","amount_cents":1000}),
                client.post("/invoices", json={"invoice_id":"I","amount_cents":2000}),
            )
            assert sorted(r.status_code for r in responses) == [201,409]
            winner = next(r.json()["amount_cents"] for r in responses if r.status_code == 201)
            assert database_rows(path) == [("I", winner)]
    asyncio.run(run())


def test_real_pytest_counts():
    result = subprocess.run([sys.executable, str(Path(four.__file__))], text=True, capture_output=True, timeout=15)
    assert result.returncode == 0, result.stderr + result.stdout
    assert result.stdout.splitlines() == [
        "pytest cases passed: 9",
        "pytest failures: 0",
        "Boundary cases: 4 | invalid cases: 3 | database cases: 2",
    ]


def test_real_pytest_wrong_expectation_fails():
    mutated = Path(four.__file__).read_text().replace('(5000, "finance")', '(5000, "standard")')
    result = subprocess.run([sys.executable, "-c", mutated], text=True, capture_output=True, timeout=15)
    assert result.returncode == 1
    assert "FAILED" in result.stdout and "test_review_boundary" in result.stdout


def test_fixture_reverse_order(tmp_path, monkeypatch):
    file = tmp_path / "test_fixture_cases.py"
    file.write_text(four.TEST_SOURCE)
    monkeypatch.setenv("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
        str(file)+"::test_isolated", str(file)+"::test_write"],
        text=True, capture_output=True, timeout=15)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "2 passed" in result.stdout


@pytest.mark.parametrize("risk", ["low", "high"])
def test_adviser_valid_human_review_and_order(risk):
    adviser, store, notifier = five.doubles()
    adviser.risk.return_value = {"risk": risk}
    interactions = Mock()
    interactions.attach_mock(store, "store")
    interactions.attach_mock(notifier, "notifier")
    assert five.review_invoice("I",1000,adviser,store,notifier) == {"status":"human_review","receipt":"review-1"}
    adviser.risk.assert_called_once_with("I",1000)
    store.save_review.assert_called_once_with("I",1000,risk)
    notifier.notify_reviewer.assert_called_once_with("review-1")
    assert [call[0] for call in interactions.mock_calls] == ["store.save_review", "notifier.notify_reviewer"]


@pytest.mark.parametrize("proposal", [
    None, [], {}, {"risk":"urgent"}, {"risk":None}, {"risk":True},
    {"risk":["low"]}, {"risk":"low","authorize_payment":True},
])
def test_invalid_ai_proposal_has_no_effects(proposal):
    adviser,store,notifier = five.doubles()
    adviser.risk.return_value = proposal
    assert five.review_invoice("I",1000,adviser,store,notifier) == {"status":"review_required","reason":"invalid_proposal"}
    store.save_review.assert_not_called()
    notifier.notify_reviewer.assert_not_called()


@pytest.mark.parametrize("invoice,amount", [
    ("",1000), (None,1000), ("I",-1), ("I",True), ("I","1000"), (" ",0)
])
def test_invalid_input_never_calls_dependencies(invoice, amount):
    adviser,store,notifier = five.doubles()
    with pytest.raises(ValueError):
        five.review_invoice(invoice,amount,adviser,store,notifier)
    adviser.risk.assert_not_called()
    store.save_review.assert_not_called()
    notifier.notify_reviewer.assert_not_called()


def test_expected_timeout_and_storage_failure():
    five.test_timeout_has_no_effects()
    five.test_storage_failure_skips_notification()


def test_unexpected_ai_error_propagates():
    adviser,store,notifier = five.doubles()
    adviser.risk.side_effect = RuntimeError("unexpected")
    with pytest.raises(RuntimeError, match="unexpected"):
        five.review_invoice("I",1000,adviser,store,notifier)
    store.save_review.assert_not_called()
    notifier.notify_reviewer.assert_not_called()


def test_notification_failure_after_save():
    adviser,store,notifier = five.doubles()
    notifier.notify_reviewer.side_effect = ConnectionError("offline")
    with pytest.raises(ConnectionError, match="offline"):
        five.review_invoice("I",1000,adviser,store,notifier)
    store.save_review.assert_called_once_with("I",1000,"low")
    notifier.notify_reviewer.assert_called_once_with("review-1")
