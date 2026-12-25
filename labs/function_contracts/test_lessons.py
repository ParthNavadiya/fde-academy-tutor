"""Actual Python behavior tests for the standalone Day 2 function examples."""
import pytest
from labs.function_contracts.lesson_1 import calculate_total, filter_open_tickets
from labs.function_contracts.lesson_2 import quote, add_tag, demonstrate_shared_default
from labs.function_contracts.lesson_3 import invoice_total, with_flag, display_total
from labs.function_contracts.lesson_4 import capture, sum_amounts, build_review, safe_options
from labs.function_contracts.lesson_5 import (
    scope_example, make_counter, make_minimum, late_binding_examples, broken_counter,
)

@pytest.mark.parametrize("quantity,price,expected", [(3,2500,7500),(0,2500,0),(4,1250,5000)])
def test_total(quantity, price, expected):
    assert calculate_total(quantity,price) == expected

@pytest.mark.parametrize("quantity,price,exception", [
    (-1,2500,ValueError),("3",2500,TypeError),(True,2500,TypeError),
    (3,-1,ValueError),(3,"2500",TypeError),(3,True,TypeError),
])
def test_total_rejects_invalid(quantity, price, exception):
    with pytest.raises(exception):
        calculate_total(quantity,price)

def test_missing_required_price():
    with pytest.raises(TypeError):
        calculate_total(3)

def test_filter_preserves_validated_inputs():
    tickets = [{"id":"T1","status":"open"},{"id":"T2","status":"closed"}]
    assert filter_open_tickets(tickets) == ["T1"]
    assert tickets == [{"id":"T1","status":"open"},{"id":"T2","status":"closed"}]

@pytest.mark.parametrize("args,kwargs,expected", [
    ((3,),{},7500),((4,),{"unit_paise":1200,"discount_paise":800},4000),
    ((2,1000),{"discount_paise":500},1500),((0,),{},0),
])
def test_quote(args,kwargs,expected):
    assert quote(*args,**kwargs) == expected

def test_argument_binding():
    with pytest.raises(TypeError):
        quote(qty=3)
    with pytest.raises(TypeError):
        quote(3,2500,100)
    with pytest.raises(TypeError):
        quote(3,2500,unit_paise=100)
    with pytest.raises(TypeError):
        quote(3,discount_paise="100")
    with pytest.raises(ValueError):
        quote(3,discount_paise=7501)

def test_shared_and_fresh_default():
    assert demonstrate_shared_default() == (["urgent"], ["urgent","billing"])
    assert demonstrate_shared_default() == (["urgent"], ["urgent","billing"])
    a,b = add_tag("urgent"), add_tag("billing")
    assert a == ["urgent"] and b == ["billing"] and a is not b
    assert add_tag("extra",a) is a and a == ["urgent","extra"]

def test_pure_calculation_and_display(capsys):
    lines = [(3,2500),(2,1000)]
    assert invoice_total(lines) == invoice_total(lines) == 9500
    assert capsys.readouterr().out == ""
    assert lines == [(3,2500),(2,1000)]
    assert display_total(9500) is None
    assert capsys.readouterr().out == "display: 9500\n"

def test_non_mutating_flag():
    original = ["mismatch"]
    assert with_flag(original,"large_total") == ["mismatch","large_total"]
    assert original == ["mismatch"]

def test_capture_and_expand():
    assert capture(5,*[6,7],**{"x":8}) == (5,(6,7),{"x":8})
    assert sum_amounts(*[100,200,300]) == 600
    assert sum_amounts() == 0
    with pytest.raises(ValueError):
        sum_amounts(True)

def test_safe_options_and_values():
    assert build_review("INV-101",**safe_options({"priority":"high"})) == {
        "invoice_id":"INV-101","priority":"high","note":""}
    with pytest.raises(ValueError):
        safe_options({"approved": True})
    with pytest.raises(ValueError):
        build_review("INV-101",priority="unknown")
    with pytest.raises(TypeError):
        build_review("INV-101",note=123)
    with pytest.raises(TypeError):
        build_review("INV-101",**{"invoice_id":"INV-102"})

def test_scope():
    assert scope_example() == ("local","enclosing","global",2)

def test_independent_counters():
    a,b = make_counter(),make_counter()
    assert (a(),a(),b(),a(),b()) == (1,2,1,3,2)
    assert make_counter(10)() == 11

@pytest.mark.parametrize("amount,expected", [(50,(False,False)),(300,(True,False)),(500,(True,True))])
def test_predicate_factory(amount,expected):
    assert (make_minimum(100)(amount), make_minimum(500)(amount)) == expected

def test_late_binding_and_nonlocal():
    assert late_binding_examples(300) == ([False,False],[True,False])
    with pytest.raises(UnboundLocalError):
        broken_counter()()
