import sqlite3
from contextlib import closing
import pytest

from labs.oop_pillars import lesson_1 as overview, lesson_2 as states
from labs.oop_pillars import lesson_3 as compose, lesson_4 as inherit
from labs.oop_pillars import lesson_5 as contracts, lesson_6 as storage


@pytest.mark.parametrize("provider,expected", [(overview.EmailNotifier(), "email: T1 closed"), (overview.SmsNotifier(), "sms: T1 closed")])
def test_pillars(provider, expected):
    a, b = overview.Ticket(1), overview.Ticket(2)
    assert overview.TicketService(provider).close_ticket(a) == expected
    assert (a.status, b.status) == ("closed", "open")
    assert isinstance(provider, overview.Notifier)


def test_abstract_overview():
    with pytest.raises(TypeError):
        overview.Notifier()


@pytest.mark.parametrize("value", [0, -1, True, "1"])
def test_overview_id(value):
    with pytest.raises(ValueError):
        overview.Ticket(value)


def test_valid_state_and_snapshot():
    a, b = states.Ticket(1), states.Ticket(2)
    a.resolve()
    snapshot = a.history
    a.close()
    assert a.status == a.history[-1] == "closed"
    assert a.history == ("open", "resolved", "closed")
    assert snapshot == ("open", "resolved")
    assert b.history == ("open",)


@pytest.mark.parametrize("initial,operation", [("open","close"),("resolved","resolve"),("closed","resolve"),("closed","close")])
def test_rejected_transitions(initial, operation):
    ticket = states.Ticket(1)
    if initial != "open":
        ticket.resolve()
    if initial == "closed":
        ticket.close()
    history = ticket.history
    with pytest.raises(ValueError):
        getattr(ticket, operation)()
    assert ticket.status == initial
    assert ticket.history == history


def test_read_only_status_and_history():
    t = states.Ticket(1)
    with pytest.raises(AttributeError):
        t.status = "closed"
    with pytest.raises(AttributeError):
        t.history.append("closed")
    assert t.history == ("open",)


@pytest.mark.parametrize("provider,expected", [(compose.EmailNotifier(),"email: T1 needs review"),(compose.ConsoleNotifier(),"console: T1 needs review")])
def test_interchangeable_notifier(provider, expected):
    assert compose.EscalationService(provider).escalate(1) == expected


def test_recording_fake():
    fake = compose.RecordingNotifier()
    assert compose.EscalationService(fake).escalate(2) == "recorded"
    assert fake.messages == ["T2 needs review"]


@pytest.mark.parametrize("value",[True,0,-2,"2"])
def test_invalid_id_does_not_send(value):
    fake = compose.RecordingNotifier()
    with pytest.raises(ValueError):
        compose.EscalationService(fake).escalate(value)
    assert fake.messages == []


def test_provider_failure_propagates():
    class FailedNotifier:
        def send(self,message):
            raise RuntimeError("provider failed")
    with pytest.raises(RuntimeError,match="provider failed"):
        compose.EscalationService(FailedNotifier()).escalate(1)


def test_substitutable_summary_and_mro():
    base = inherit.Ticket(1,"Filter")
    child = inherit.PriorityTicket(2," Outage ","high")
    assert inherit.show(base) == "T1: Filter"
    assert inherit.show(child) == "T2: Outage [high]"
    assert isinstance(child,inherit.Ticket)
    assert inherit.PriorityTicket.__mro__ == (inherit.PriorityTicket,inherit.Ticket,object)


@pytest.mark.parametrize("ticket_id,title,priority",[(0,"Outage","high"),(True,"Outage","high"),(2," ","high"),(2,"Outage","urgent")])
def test_subclass_validation(ticket_id,title,priority):
    with pytest.raises(ValueError):
        inherit.PriorityTicket(ticket_id,title,priority)


def test_missing_base_initialization():
    class Broken(inherit.Ticket):
        def __init__(self):
            pass
    with pytest.raises(AttributeError):
        Broken().summary()


def test_duck_typing_and_nominal_abc():
    p = contracts.PlainNotifier()
    c = contracts.ConsoleNotifier()
    assert contracts.notify(p,"review") == "plain: review"
    assert contracts.notify(c,"review") == "console: review"
    assert not isinstance(p,contracts.BaseNotifier)
    assert isinstance(c,contracts.BaseNotifier)
    assert isinstance(p,contracts.Notifier)


def test_incomplete_abc_instantiate():
    class Incomplete(contracts.BaseNotifier):
        pass
    with pytest.raises(TypeError):
        contracts.BaseNotifier()
    with pytest.raises(TypeError):
        Incomplete()


def test_runtime_check_is_not_signature_validation():
    bad = contracts.WrongSignature()
    assert isinstance(bad,contracts.Notifier)
    with pytest.raises(TypeError):
        contracts.notify(bad,"review")
    assert not isinstance(object(),contracts.Notifier)


@pytest.fixture(params=["memory","sqlite"])
def repository(request):
    if request.param == "memory":
        yield storage.MemoryRepository()
    else:
        with closing(sqlite3.connect(":memory:")) as conn:
            yield storage.SQLiteRepository(conn)


def test_repository_contract(repository):
    service = storage.TicketService(repository)
    assert service.lookup(1) is None
    service.register(1," Outage ")
    assert service.lookup(1) == "Outage"
    service.register(1,"Resolved")
    service.register(2,"Filter")
    assert service.lookup(1) == "Resolved"
    assert service.lookup(2) == "Filter"
    assert service.lookup(3) is None


@pytest.mark.parametrize("ticket_id,title",[(0,"Title"),(True,"Title"),("1","Title"),(1," "),(1,None),(2**63,"Overflow")])
def test_storage_validation(repository,ticket_id,title):
    service=storage.TicketService(repository)
    with pytest.raises(ValueError):
        service.register(ticket_id,title)
    assert service.lookup(1) is None


def test_sql_bound_values_and_upsert():
    with closing(sqlite3.connect(":memory:")) as conn:
        repo=storage.SQLiteRepository(conn)
        service=storage.TicketService(repo)
        service.register(1,"O'Brien")
        assert service.lookup(1) == "O'Brien"
        service.register(1,"'); DROP TABLE tickets; --")
        assert service.lookup(1) == "'); DROP TABLE tickets; --"
        assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 1


def test_memory_repository_isolation():
    a,b=storage.MemoryRepository(),storage.MemoryRepository()
    a.save(1,"A")
    assert b.get(1) is None


def test_file_database_persists(tmp_path):
    path=tmp_path/"tickets.sqlite"
    with closing(sqlite3.connect(path)) as conn:
        storage.TicketService(storage.SQLiteRepository(conn)).register(1,"Saved")
    with closing(sqlite3.connect(path)) as conn:
        assert storage.TicketService(storage.SQLiteRepository(conn)).lookup(1) == "Saved"


def test_reject_before_repository_call():
    class RecordingRepository:
        def __init__(self):
            self.writes=[]
        def save(self,ticket_id,title):
            self.writes.append((ticket_id,title))
        def get(self,ticket_id):
            return None
    repo=RecordingRepository()
    service=storage.TicketService(repo)
    with pytest.raises(ValueError):
        service.register(1," ")
    assert repo.writes == []
    service.register(2," Valid ")
    assert repo.writes == [(2,"Valid")]

def test_storage_boundary(repository):
    service=storage.TicketService(repository)
    service.register(storage.MAX_TICKET_ID,"Boundary")
    assert service.lookup(storage.MAX_TICKET_ID) == "Boundary"
    with pytest.raises(ValueError):
        service.lookup(storage.MAX_TICKET_ID+1)
