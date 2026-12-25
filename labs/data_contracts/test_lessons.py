from copy import deepcopy
from dataclasses import asdict, FrozenInstanceError, replace
import json
import pytest
from pydantic import ValidationError

from labs.data_contracts import lesson_1 as basics, lesson_2 as defaults
from labs.data_contracts import lesson_3 as checking, lesson_4 as types
from labs.data_contracts import lesson_5 as boundary


def test_dataclass_methods():
    a,b=basics.InvoiceLine("A",2,1500),basics.InvoiceLine("A",2,1500)
    assert a == b and a is not b
    assert repr(a) == "InvoiceLine(sku='A', quantity=2, unit_price_paise=1500)"
    assert asdict(a) == {"sku":"A","quantity":2,"unit_price_paise":1500}
    assert a.total_paise() == 3000


def test_unchecked_dataclass():
    line=basics.InvoiceLine("A","2",3)
    assert type(line.quantity) is str
    assert line.total_paise() == "222"


def test_safe_default_factories():
    a,b=defaults.InvoiceDraft(1),defaults.InvoiceDraft(2)
    a.notes.append("Review")
    a.lines.append(defaults.InvoiceLine("A",2,1500))
    assert b.notes == [] and b.lines == []
    assert a.notes is not b.notes and a.lines is not b.lines
    supplied=[]
    c=defaults.InvoiceDraft(3,notes=supplied)
    assert c.notes is supplied


def test_frozen_assignment_and_nested_mutability():
    line=defaults.InvoiceLine("A",2,1500)
    with pytest.raises(FrozenInstanceError):
        line.quantity=3
    nested=defaults.FrozenWithList()
    nested.notes.append("Mutable")
    assert nested.notes == ["Mutable"]


def test_replace_checks_and_keeps_original():
    original=defaults.InvoiceLine("A",2,1500)
    updated=replace(original,quantity=3)
    assert updated is not original
    assert original.total_paise() == 3000 and updated.total_paise() == 4500
    with pytest.raises(ValueError):
        replace(original,quantity=0)
    assert original.quantity==2


@pytest.mark.parametrize("sku,qty,price,error",[("",1,0,ValueError),(" ",1,0,ValueError),(5,1,0,ValueError),("A",True,1,TypeError),("A",1,False,TypeError),("A","2",1,TypeError),("A",0,1,ValueError),("A",1,-1,ValueError)])
def test_dataclass_post_init(sku,qty,price,error):
    with pytest.raises(error):
        defaults.InvoiceLine(sku,qty,price)


def test_unchecked_function():
    assert checking.calculate_total("2",3) == "222"
    assert checking.calculate_total(True,3) == 3
    assert isinstance(True,int)


@pytest.mark.parametrize("qty,price,expected",[(2,1500,3000),(1,0,0)])
def test_checked_total(qty,price,expected):
    assert checking.checked_total(qty,price)==expected


@pytest.mark.parametrize("qty,price,error",[("2",3,TypeError),(True,3,TypeError),(1,False,TypeError),(1,1.0,TypeError),(0,1500,ValueError),(1,-1,ValueError)])
def test_invalid_total(qty,price,error):
    with pytest.raises(error):
        checking.checked_total(qty,price)


@pytest.mark.parametrize("value,expected",[(1,1),("001",1),("01",1),(types.MAX_INVOICE_ID,types.MAX_INVOICE_ID),(str(types.MAX_INVOICE_ID),types.MAX_INVOICE_ID)])
def test_normalize_id(value,expected):
    assert types.normalize_invoice_id(value)==expected


@pytest.mark.parametrize("value,error",[(True,TypeError),(1.0,TypeError),(None,TypeError),("1.5",ValueError),("１２",ValueError),("0",ValueError),(0,ValueError),(-1,ValueError),(" 1",ValueError),("+1",ValueError),("1"*20,ValueError),(str(types.MAX_INVOICE_ID+1),ValueError),(types.MAX_INVOICE_ID+1,ValueError)])
def test_invalid_id(value,error):
    with pytest.raises(error):
        types.normalize_invoice_id(value)


def test_optional_and_generic():
    assert types.lookup_title({1:"A"},1)=="A"
    assert types.lookup_title({1:"A"},2) is None
    assert types.display_title()=="Not found"
    assert types.display_title("")==""
    assert types.first_or_none([1,2])==1
    assert types.first_or_none(("A","B"))=="A"
    assert types.first_or_none([]) is None


def test_valid_pydantic_invoice_and_roundtrip():
    raw=boundary.sample_payload()
    invoice=boundary.InvoiceInput.model_validate(raw)
    assert invoice.lines[0].sku=="A"
    assert raw["lines"][0]["sku"]==" A "
    assert invoice.note is None
    assert invoice.declared_total_paise==5000
    assert boundary.InvoiceInput.model_validate_json(json.dumps(raw))==invoice
    assert boundary.InvoiceInput.model_validate_json(invoice.model_dump_json())==invoice
    assert invoice.model_dump()["lines"][0]["quantity"]==2


@pytest.mark.parametrize("key,value,loc,error_type",[
    ("quantity","2",("lines",0,"quantity"),"int_type"),
    ("quantity",True,("lines",0,"quantity"),"int_type"),
    ("quantity",2.0,("lines",0,"quantity"),"int_type"),
    ("quantity",0,("lines",0,"quantity"),"greater_than"),
    ("quantity",10001,("lines",0,"quantity"),"less_than_equal"),
    ("unit_price_paise",-1,("lines",0,"unit_price_paise"),"greater_than_equal"),
    ("unit_price_paise",100000001,("lines",0,"unit_price_paise"),"less_than_equal"),
    ("sku"," ",("lines",0,"sku"),"value_error"),
    ("sku","X"*65,("lines",0,"sku"),"string_too_long"),
    ("discount",5,("lines",0,"discount"),"extra_forbidden"),
])
def test_nested_field_errors(key,value,loc,error_type):
    raw=boundary.sample_payload()
    raw["lines"][0][key]=value
    with pytest.raises(ValidationError) as error:
        boundary.InvoiceInput.model_validate(raw)
    assert (loc,error_type) in [(e["loc"],e["type"]) for e in error.value.errors()]


@pytest.mark.parametrize("key,value,loc,error_type",[
    ("status","approved",("status",),"extra_forbidden"),
    ("declared_total_paise",4999,(),"value_error"),
    ("declared_total_paise",-1,("declared_total_paise",),"greater_than_equal"),
    ("lines",[],("lines",),"too_short"),
    ("lines",[{"sku":"A","quantity":1,"unit_price_paise":0}]*101,("lines",),"too_long"),
    ("currency","USD",("currency",),"literal_error"),
    ("invoice_id","1",("invoice_id",),"int_type"),
    ("invoice_id",True,("invoice_id",),"int_type"),
    ("invoice_id",2**63,("invoice_id",),"less_than_equal"),
    ("note","X"*501,("note",),"string_too_long"),
])
def test_invoice_errors(key,value,loc,error_type):
    raw=boundary.sample_payload()
    raw[key]=value
    with pytest.raises(ValidationError) as error:
        boundary.InvoiceInput.model_validate(raw)
    assert (loc,error_type) in [(e["loc"],e["type"]) for e in error.value.errors()]


def test_zero_price_and_upper_bound():
    raw=boundary.sample_payload()
    raw["lines"]=[{"sku":"A","quantity":1,"unit_price_paise":0}]
    raw["declared_total_paise"]=0
    assert boundary.InvoiceInput.model_validate(raw).declared_total_paise==0
    raw["invoice_id"]=2**63-1
    raw["lines"]=[{"sku":"A","quantity":10000,"unit_price_paise":100000000}]*100
    raw["declared_total_paise"]=100_000_000_000_000
    assert boundary.InvoiceInput.model_validate(raw).declared_total_paise==100_000_000_000_000


def test_error_summary_excludes_raw_payload():
    raw=boundary.sample_payload()
    raw["status"]="private-example"
    with pytest.raises(ValidationError) as error:
        boundary.InvoiceInput.model_validate(raw)
    summary=boundary.error_summary(error.value)
    assert summary=="status: extra_forbidden"
    assert "private-example" not in summary


def test_missing_required_field_and_json_strictness():
    raw=boundary.sample_payload()
    del raw["currency"]
    with pytest.raises(ValidationError) as error:
        boundary.InvoiceInput.model_validate(raw)
    assert error.value.errors()[0]["type"]=="missing"
    raw=boundary.sample_payload()
    raw["lines"][0]["quantity"]="2"
    with pytest.raises(ValidationError) as error:
        boundary.InvoiceInput.model_validate_json(json.dumps(raw))
    assert error.value.errors()[0]["type"]=="int_type"


def test_model_copy_update_is_not_validation():
    invoice=boundary.InvoiceInput.model_validate(boundary.sample_payload())
    copied=invoice.model_copy(update={"declared_total_paise":4999})
    assert copied.declared_total_paise==4999
    assert invoice.declared_total_paise==5000
    with pytest.raises(ValidationError):
        boundary.InvoiceInput.model_validate(copied.model_dump())
