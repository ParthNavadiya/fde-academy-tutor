import json
from io import StringIO

import pytest

from labs.exception_flow import lesson_1 as l1, lesson_2 as l2, lesson_3 as l3, lesson_4 as l4


@pytest.mark.parametrize("raw,expected", [("1",1),("1000",1000),(" 4 ",4),("+5",5)])
def test_parse_accepted(raw, expected):
    assert l1.parse_quantity(raw) == expected


@pytest.mark.parametrize("raw", ["abc","0","1001","-1","3.5","",None,True,3])
def test_parse_rejected(raw):
    with pytest.raises(ValueError):
        l1.parse_quantity(raw)


def test_batch_continues():
    assert l1.review_quantities(["4","bad","12"]) == [
        "accepted: 4", "review: invalid quantity", "accepted: 12"
    ]


def test_unexpected_batch_failure(monkeypatch):
    def bug(raw):
        raise RuntimeError("unexpected")
    monkeypatch.setattr(l1,"parse_quantity",bug)
    with pytest.raises(RuntimeError, match="unexpected"):
        l1.review_quantities(["4"])


@pytest.mark.parametrize("raw,value,event", [("4",4,"else: parsed 4"),("abc",None,"except: invalid integer")])
def test_attempt_return(raw,value,event):
    events = []
    assert l2.attempt(raw,events) == value
    assert events == [event,"finally: finished attempt"]


def test_else_failure():
    events = []
    with pytest.raises(RuntimeError,match="downstream failed"):
        l2.attempt("7",events,fail_after_parse=True)
    assert events == ["else: parsed 7","finally: finished attempt"]


def test_wrong_type_finally():
    events = []
    with pytest.raises(TypeError):
        l2.attempt(None,events)
    assert events == ["finally: finished attempt"]


def test_finally_overrides_return_and_error():
    def bad():
        try:
            raise RuntimeError("hidden")
        finally:
            return "masked"
    assert bad() == "masked"  # Deliberately demonstrate the anti-pattern.


@pytest.mark.parametrize("raw,result", [
    ('{"text":"alpha beta"}',"words: 2"),
    ('{"text":',"review: malformed JSON"),
    ('{"text":""}',"review: invalid document shape"),
    ('{"text": 4}',"review: invalid document shape"),
    ('[]',"review: invalid document shape"),
    ('null',"review: invalid document shape"),
    ('{}',"review: invalid document shape"),
])
def test_stream_closes(raw,result):
    stream = StringIO(raw)
    assert l3.boundary(lambda:stream) == result
    assert stream.closed


def test_missing_file_safe_message():
    def missing():
        raise FileNotFoundError("/private/customer.json")
    assert l3.boundary(missing) == "failed: document could not be read"


def test_unexpected_read_bug_closes():
    class BrokenStream(StringIO):
        def read(self, *args, **kwargs):
            raise RuntimeError("bug")
    stream = BrokenStream()
    with pytest.raises(RuntimeError,match="bug"):
        l3.boundary(lambda:stream)
    assert stream.closed


def test_io_error_closes():
    class BrokenStream(StringIO):
        def read(self, *args, **kwargs):
            raise OSError("private details")
    stream = BrokenStream()
    assert l3.boundary(lambda:stream) == "failed: document could not be read"
    assert stream.closed


def test_raw_parse_error_propagates_and_closes():
    stream = StringIO("{")
    with pytest.raises(json.JSONDecodeError):
        l3.review_document(lambda:stream)
    assert stream.closed


VALID = '{"text":"alpha beta"}'


@pytest.mark.parametrize("raw", ["{","null","[]","{}",'{"text":""}','{"text":" "}','{"text":7}',None,
                               json.dumps({"text":"x"*10001})," "*20001])
def test_invalid_input_no_provider_call(raw):
    provider = l4.FakeSummarizer()
    assert l4.boundary(raw,provider) == l4.Outcome(400,"document needs correction")
    assert provider.calls == 0


def test_json_cause():
    with pytest.raises(l4.InvalidDocument) as exc:
        l4.extract_text("{")
    assert isinstance(exc.value.__cause__,json.JSONDecodeError)


def test_valid_length_boundary():
    text = "a"*10000
    assert l4.extract_text(json.dumps({"text":text})) == text


@pytest.mark.parametrize("mode,status,message", [
    ("ok",200,"words: 2"),("timeout",503,"provider temporarily unavailable"),
    ("connection",503,"provider temporarily unavailable"),("invalid",502,"invalid provider response")
])
def test_boundary_outcome(mode,status,message):
    provider = l4.FakeSummarizer(mode)
    assert l4.boundary(VALID,provider) == l4.Outcome(status,message)
    assert provider.calls == 1
    assert "internal" not in message


@pytest.mark.parametrize("mode,cause",[("timeout",TimeoutError),("connection",ConnectionError)])
def test_chaining(mode,cause):
    with pytest.raises(l4.ProviderUnavailable) as exc:
        l4.review(VALID,l4.FakeSummarizer(mode))
    assert isinstance(exc.value.__cause__,cause)


@pytest.mark.parametrize("output",[None,123," ",""])
def test_invalid_output(output):
    class Fake:
        def summarize(self,text): return output
    assert l4.boundary(VALID,Fake()) == l4.Outcome(502,"invalid provider response")


def test_unexpected_provider_error_propagates():
    provider = l4.FakeSummarizer("bug")
    with pytest.raises(TypeError,match="unexpected"):
        l4.boundary(VALID,provider)
    assert provider.calls == 1


def test_provider_input_is_exact():
    class Fake:
        def summarize(self,text):
            assert text == " alpha beta "
            return "valid"
    assert l4.boundary('{"text":" alpha beta "}',Fake()) == l4.Outcome(200,"valid")
