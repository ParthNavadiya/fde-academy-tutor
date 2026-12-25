"""Behavior tests for the standalone Day 2 OOP examples."""
import pytest
from labs.oop_classes.lesson_1 import Ticket as BasicTicket
from labs.oop_classes.lesson_2 import Ticket as ValidatedTicket
from labs.oop_classes.lesson_3 import Ticket as FactoryTicket, SupportTicket
from labs.oop_classes.lesson_4 import Ticket as PropertyTicket, demonstrate_shared_class_list


def test_basic_construction_and_summary():
    a = BasicTicket(1, "Outage")
    assert a.ticket_id == 1 and a.title == "Outage"
    assert a.summary() == "T1: Outage (open)"


def test_receiver_and_explicit_self():
    a, b = BasicTicket(1, "A"), BasicTicket(2, "B")
    a.mark_closed()
    assert (a.status, b.status) == ("closed", "open")
    BasicTicket.mark_closed(b)
    assert b.status == "closed"


def test_alias_and_identity():
    a, b = BasicTicket(1, "A"), BasicTicket(1, "A")
    alias = a
    assert alias is a and a is not b
    alias.mark_closed()
    assert a.status == "closed" and b.status == "open"


@pytest.mark.parametrize("ticket_id,title,error", [
    (True,"A",TypeError),("1","A",TypeError),(0,"A",ValueError),
    (-1,"A",ValueError),(1,"  ",ValueError),(1,123,TypeError),
])
def test_invalid_constructor(ticket_id,title,error):
    with pytest.raises(error):
        ValidatedTicket(ticket_id,title)


def test_missing_required_argument():
    with pytest.raises(TypeError):
        ValidatedTicket(1)


def test_fresh_state_and_idempotent_close():
    a,b = ValidatedTicket(1," Outage "),ValidatedTicket(2,"Filter")
    assert a.title == "Outage"
    assert a.comments is not b.comments
    a.add_comment(" Customer contacted ")
    a.mark_closed()
    a.mark_closed()
    assert a.status == "closed" and a.comments == ["Customer contacted"]
    assert b.status == "open" and b.comments == []


@pytest.mark.parametrize("comment,error", [("",ValueError),("  ",ValueError),(None,TypeError)])
def test_comment_validation(comment,error):
    a = ValidatedTicket(1,"A")
    with pytest.raises(error):
        a.add_comment(comment)
    assert not a.comments


def test_classmethod_construction():
    a = FactoryTicket.from_dict({"ticket_id":1,"title":" A "})
    assert type(a) is FactoryTicket and a.title == "A" and a.status == "open"


def test_compatible_subclass_factory():
    b = SupportTicket.from_dict({"ticket_id":2,"title":"B"})
    assert type(b) is SupportTicket and b.ticket_id == 2
    assert type(b.from_dict({"ticket_id":3,"title":"C"})) is SupportTicket


@pytest.mark.parametrize("value,expected", [
    (1,True),(0,False),(-1,False),(True,False),("1",False),
])
def test_static_id(value,expected):
    assert FactoryTicket.valid_id(value) is expected


@pytest.mark.parametrize("data,error", [
    ({"ticket_id":1},ValueError),
    ({"ticket_id":1,"title":"A","status":"closed"},ValueError),
    ({"ticket_id":True,"title":"A"},ValueError),
    ({"ticket_id":1,"title":""},ValueError),
    ([],TypeError),
])
def test_factory_validation(data,error):
    with pytest.raises(error):
        FactoryTicket.from_dict(data)


def test_class_shadow():
    a,b = PropertyTicket(1,"A"),PropertyTicket(2,"B")
    a.DEFAULT_QUEUE = "vip"
    assert (a.DEFAULT_QUEUE,b.DEFAULT_QUEUE,PropertyTicket.DEFAULT_QUEUE) == ("vip","support","support")


def test_shared_class_bug_isolated():
    assert demonstrate_shared_class_list() == (["A only"],["A only"])
    assert demonstrate_shared_class_list() == (["A only"],["A only"])


@pytest.mark.parametrize("value", ["urgent","",None,123])
def test_invalid_priority_retains_previous(value):
    a = PropertyTicket(1,"A")
    a.priority = "high"
    with pytest.raises(ValueError):
        a.priority = value
    assert a.priority == "high"
    with pytest.raises(ValueError):
        PropertyTicket(1,"A",value)


def test_valid_priority():
    a = PropertyTicket(1,"A","low")
    assert a.priority == "low"
    a.priority = "medium"
    assert a.priority == "medium"


def test_read_only_status_and_snapshot():
    a,b = PropertyTicket(1,"A"),PropertyTicket(2,"B")
    a.add_comment("Investigate")
    snapshot = a.comments
    a.add_comment("Resolved")
    assert snapshot == ("Investigate",)
    assert a.comments == ("Investigate","Resolved") and a.comment_count == 2
    assert b.comments == () and b.comment_count == 0
    a.mark_closed()
    with pytest.raises(AttributeError):
        a.status = "open"
    assert a.status == "closed" and b.status == "open"


def test_blank_property_comment():
    a = PropertyTicket(1,"A")
    with pytest.raises(ValueError):
        a.add_comment(" ")
    assert a.comment_count == 0
