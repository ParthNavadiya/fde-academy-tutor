import json
from io import StringIO

import pytest
from pydantic import ValidationError

from labs.validation_logging import lesson_1 as l1, lesson_2 as l2, lesson_3 as l3


@pytest.mark.parametrize("title,expected",[("  Replace pump  ","Replace pump"),("x"*120,"x"*120),("a","a")])
def test_valid_title(title,expected):
    assert l1.validate_ticket({"title":title}) == l1.Ticket(expected)


@pytest.mark.parametrize("payload",[None,[],{},{"title":" "},{"title":None},{"title":3},{"title":True},{"title":"x"*121}])
def test_invalid_title(payload):
    with pytest.raises(l1.InvalidTicketError) as exc:
        l1.validate_ticket(payload)
    assert exc.value.code == "invalid_ticket"


@pytest.mark.parametrize("payload,accepted",[({"title":"PRIVATE_TITLE","notes":"PRIVATE_NOTE"},True),({"notes":"PRIVATE_NOTE"},False)])
def test_safe_ticket_logs(payload,accepted):
    stream=StringIO()
    logger=l1.make_logger(stream)
    response=l1.handle_ticket(payload,"req-1",logger)
    log=stream.getvalue()
    assert response == ("Ticket validated." if accepted else "Please provide a valid ticket title.")
    assert ("INFO ticket.accepted" if accepted else "WARNING ticket.rejected") in log
    assert "request_id=req-1" in log
    assert "PRIVATE_" not in log
    assert len(log.splitlines()) == 1


@pytest.mark.parametrize("request_id",[None,"req-","req-１２","req-1\nsecret","x"*100])
def test_invalid_ticket_correlation_id(request_id):
    stream=StringIO()
    with pytest.raises(ValueError,match="invalid application request ID"):
        l1.handle_ticket({"title":"valid"},request_id,l1.make_logger(stream))
    assert not stream.getvalue()


def test_unexpected_ticket_failure(monkeypatch):
    def bug(raw):
        raise RuntimeError("unexpected")
    monkeypatch.setattr(l1,"validate_ticket",bug)
    stream=StringIO()
    with pytest.raises(RuntimeError,match="unexpected"):
        l1.handle_ticket({"title":"valid"},"req-1",l1.make_logger(stream))
    assert not stream.getvalue()


VALID={"invoice_id":"INV-1","quantity":2,"unit_price_cents":500,"total_cents":1000,"status":"draft"}


def test_valid_invoice_and_transition_no_mutation():
    invoice=l2.validate_invoice(VALID)
    assert l2.approve(invoice) == l2.ApprovalDecision("INV-1","approved")
    assert invoice.status == "draft"
    assert l2.boundary(VALID) == (200,"approved")
    assert VALID["status"] == "draft"


@pytest.mark.parametrize("update",[
    {"quantity":"2"},{"quantity":True},{"quantity":0},{"quantity":1001},
    {"unit_price_cents":0},{"unit_price_cents":1000001},{"unit_price_cents":500.0},
    {"total_cents":900},{"total_cents":0},{"status":"unknown"},{"extra":"PRIVATE"},
    {"invoice_id":"BAD"},{"invoice_id":"INV-1\nprivate"},{"invoice_id":1},
])
def test_strict_invoice_invalid(update):
    raw={**VALID,**update}
    assert l2.boundary(raw) == (422,"correct invoice fields")
    with pytest.raises(l2.InvalidInvoice) as exc:
        l2.validate_invoice(raw)
    assert isinstance(exc.value.__cause__,ValidationError)


@pytest.mark.parametrize("raw",[None,[],{}, {k:v for k,v in VALID.items() if k!="total_cents"}])
def test_nonobject_or_missing_invoice(raw):
    assert l2.boundary(raw) == (422,"correct invoice fields")


@pytest.mark.parametrize("status",["approved","sent"])
def test_state_conflict(status):
    raw={**VALID,"status":status}
    assert l2.boundary(raw) == (409,"invoice cannot be approved in its current state")
    with pytest.raises(l2.ApprovalConflict):
        l2.approve(l2.validate_invoice(raw))


def test_numeric_upper_boundary():
    assert l2.boundary({**VALID,"quantity":1000,"unit_price_cents":1000000,"total_cents":1000000000}) == (200,"approved")


def test_frozen_model():
    invoice=l2.validate_invoice(VALID)
    with pytest.raises(ValidationError):
        invoice.quantity=3


def test_unexpected_transition_error(monkeypatch):
    def bug(invoice):
        raise RuntimeError("unexpected")
    monkeypatch.setattr(l2,"approve",bug)
    with pytest.raises(RuntimeError,match="unexpected"):
        l2.boundary(VALID)


ID="1"*32
FIELDS={"level","event","request_id","status","error_code","result_count","duration_ms"}


def run(mode,query="PRIVATE_QUERY",request_id=ID):
    stream=StringIO()
    retriever=l3.FakeRetriever(mode)
    clock=iter([2.0,2.25]).__next__
    outcome=l3.run_retrieval(query,retriever,request_id,l3.make_logger(stream),clock)
    return outcome,retriever,stream.getvalue()


@pytest.mark.parametrize("mode,status,code,level,count",[
    ("ok","success","none","INFO",2),("empty","no_results","none","INFO",0),
    ("timeout","failed","dependency_unavailable","WARNING",0),
    ("connection","failed","dependency_unavailable","WARNING",0),
    ("invalid","failed","invalid_response","ERROR",0),
])
def test_retrieval_outcomes(mode,status,code,level,count):
    outcome,retriever,log=run(mode)
    assert outcome == (status,count)
    assert retriever.calls == 1
    event=json.loads(log)
    assert set(event) == FIELDS
    assert event == {"level":level,"event":"retrieval.completed","request_id":ID,
                     "status":status,"error_code":code,"result_count":count,"duration_ms":250}
    assert "PRIVATE_QUERY" not in log
    assert "synthetic document" not in log
    assert "private dependency" not in log
    assert "private connection" not in log
    assert len(log.splitlines()) == 1


@pytest.mark.parametrize("query",["","  ",None,True,"a"*1001])
def test_invalid_query_no_provider(query):
    outcome,retriever,log=run("ok",query)
    assert outcome == ("rejected",0)
    assert retriever.calls == 0
    assert json.loads(log)["error_code"] == "invalid_query"


@pytest.mark.parametrize("output",[None,{},[" "],[3],["valid",None],"text"])
def test_invalid_provider_result(output):
    class Fake:
        def search(self,query): return output
    stream=StringIO()
    result=l3.run_retrieval("query",Fake(),ID,l3.make_logger(stream),iter([0,0.125]).__next__)
    assert result == ("failed",0)
    assert json.loads(stream.getvalue())["error_code"] == "invalid_response"


def test_unexpected_error_logged_and_propagated():
    stream=StringIO()
    provider=l3.FakeRetriever("bug")
    with pytest.raises(TypeError,match="private implementation"):
        l3.run_retrieval("PRIVATE_QUERY",provider,ID,l3.make_logger(stream),iter([0,0.125]).__next__)
    event=json.loads(stream.getvalue())
    assert event["level"] == "ERROR"
    assert event["error_code"] == "unexpected_error"
    assert "private implementation" not in stream.getvalue()
    assert provider.calls == 1


@pytest.mark.parametrize("bad_id",[None,"x"*32,"A"*32,"1"*31,"1"*32+"\nsecret"])
def test_invalid_retrieval_id_never_logged(bad_id):
    stream=StringIO()
    provider=l3.FakeRetriever()
    with pytest.raises(ValueError,match="invalid application request ID"):
        l3.run_retrieval("query",provider,bad_id,l3.make_logger(stream))
    assert provider.calls == 0
    assert not stream.getvalue()


def test_distinct_correlation_ids_and_multiple_calls():
    stream=StringIO()
    provider=l3.FakeRetriever()
    logger=l3.make_logger(stream)
    for request_id in ["1"*32,"2"*32]:
        l3.run_retrieval("query",provider,request_id,logger,iter([0,0.125]).__next__)
    assert [json.loads(line)["request_id"] for line in stream.getvalue().splitlines()] == ["1"*32,"2"*32]
    assert provider.calls == 2
