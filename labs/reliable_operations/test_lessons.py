import asyncio
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from . import lesson_1 as one, lesson_2 as two, lesson_3 as three, lesson_4 as four, lesson_5 as five


@pytest.mark.parametrize("outcomes,attempts,calls", [
    (["ok"], 3, 1), (["timeout","ok"], 3, 2),
    (["timeout","timeout","ok"], 3, 3),
])
def test_safe_reads(outcomes, attempts, calls):
    reader = one.FakeReader(outcomes)
    assert one.read_with_retry(reader, attempts) == "document"
    assert reader.calls == calls


@pytest.mark.parametrize("attempts", [0, -1, 11, True, 1.5, "3"])
def test_attempt_validation(attempts):
    reader = one.FakeReader(["ok"])
    with pytest.raises(ValueError):
        one.read_with_retry(reader, attempts)
    assert reader.calls == 0


@pytest.mark.parametrize("attempts", [1, 2, 3])
def test_exhaustion(attempts):
    reader = one.FakeReader(["timeout"] * attempts)
    with pytest.raises(TimeoutError):
        one.read_with_retry(reader, attempts)
    assert reader.calls == attempts


def test_permanent_and_ambiguous():
    reader = one.FakeReader(["invalid","ok"])
    with pytest.raises(one.InvalidRequest):
        one.read_with_retry(reader)
    assert reader.calls == 1
    writer = one.FakeWriteService()
    with pytest.raises(TimeoutError):
        writer.submit("op")
    assert writer.status("op") == "committed"
    assert writer.status("missing") == "unknown"
    assert writer.effects == 1


@pytest.mark.parametrize("outcomes,expected", [
    (["ok"], []), (["transient","ok"], [.1]),
    (["transient","transient","ok"], [.1,.2]),
    (["transient"]*4+["ok"], [.1,.2,.4,.4]),
    (["hang","ok"], [.1]),
])
def test_async_recovery(outcomes, expected):
    async def run():
        reader = two.FakeReader(outcomes)
        delays = []
        async def pause(delay):
            delays.append(delay)
            await asyncio.sleep(0)
        assert await two.retry_read(reader.read, max_attempts=5,
                                    attempt_timeout=.02, pause=pause) == "document"
        assert reader.calls == len(expected)+1
        assert delays == expected
    asyncio.run(run())


@pytest.mark.parametrize("outcomes,error,calls", [
    (["invalid","ok"], ValueError, 1),
    (["transient"]*3, ConnectionError, 3),
])
def test_async_failure(outcomes,error,calls):
    async def run():
        reader = two.FakeReader(outcomes)
        delays=[]
        async def pause(delay): delays.append(delay)
        with pytest.raises(error):
            await two.retry_read(reader.read, pause=pause)
        assert reader.calls == calls
        assert len(delays) == calls-1
    asyncio.run(run())


@pytest.mark.parametrize("value", [0, -1, 61, float("nan"), float("inf"), True, "1"])
@pytest.mark.parametrize("field", ["attempt_timeout", "total_timeout"])
def test_invalid_deadline(value, field):
    reader = two.FakeReader(["ok"])
    with pytest.raises(ValueError):
        asyncio.run(two.retry_read(reader.read, **{field:value}))
    assert reader.calls == 0


def test_outer_deadline_interrupts_hang_and_backoff():
    async def run():
        reader = two.FakeReader(["hang","ok"])
        with pytest.raises(TimeoutError):
            await two.retry_read(reader.read, attempt_timeout=1, total_timeout=.02)
        assert reader.calls == 1
        reader = two.FakeReader(["transient","ok"])
        async def hang(_): await asyncio.Event().wait()
        with pytest.raises(TimeoutError):
            await two.retry_read(reader.read, total_timeout=.02, pause=hang)
        assert reader.calls == 1
    asyncio.run(run())


def test_external_cancellation_propagates():
    async def run():
        started = asyncio.Event()
        async def read():
            started.set()
            await asyncio.Event().wait()
        task=asyncio.create_task(two.retry_read(read))
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError): await task
        assert task.cancelled()
    asyncio.run(run())


def test_memory_replay_and_conflict():
    gateway=three.MemoryGateway()
    args=("a","op","INV-1",1000)
    with pytest.raises(TimeoutError):
        gateway.submit(*args,lose_response=True)
    receipt=gateway.submit(*args)
    for _ in range(5): assert gateway.submit(*args) is receipt
    assert gateway.effects==1
    for changed in [("a","op","INV-2",1000), ("a","op","INV-1",2000)]:
        with pytest.raises(three.KeyConflict): gateway.submit(*changed)
    assert gateway.effects==1
    assert gateway.submit("b","op","INV-1",1000)!=receipt
    assert gateway.effects==2


@pytest.mark.parametrize("args", [
    ("","op","i",1), ("a","a b","i",1), ("a","op","i/2",1),
    ("a","op","i",0), ("a","op","i",True), ("a","op","i",1.5),
    ("a","op","i",1000000001), ("a","x"*65,"i",1),
])
def test_invalid_request(args):
    gateway=three.MemoryGateway()
    with pytest.raises(ValueError): gateway.submit(*args)
    with pytest.raises(ValueError): five.request_hash(*args)
    assert gateway.effects==0


@pytest.mark.parametrize("attempt,window,delay",[(1,100,50),(2,200,100),(3,400,200),(4,400,200),(10,400,200)])
def test_jitter(attempt,window,delay):
    assert four.full_jitter_ms(attempt,100,400,.5)==(window,delay)


@pytest.mark.parametrize("sample,delay", [(0,0), (.25,100), (1,400)])
def test_jitter_boundaries(sample,delay):
    assert four.full_jitter_ms(3,100,400,sample)==(400,delay)


@pytest.mark.parametrize("args", [(0,100,400,.5),(True,100,400,.5),(1,0,400,.5),(1,500,400,.5),(1,100,400,-1),(1,100,400,float("nan")),(1,100,400,1.1)])
def test_invalid_jitter(args):
    with pytest.raises(ValueError): four.full_jitter_ms(*args)


@pytest.mark.parametrize("elapsed,attempt,expected", [
    (800,2,four.RetryPlan(100,1000)),
    (1500,2,four.RetryPlan(100,400)),
    (1700,2,four.RetryPlan(100,200)),
    (1800,2,None), (0,5,None), (2000,1,None)
])
def test_budget(elapsed,attempt,expected):
    assert four.plan_retry(attempt,5,elapsed,2000,1000,200,100,400,.5)==expected


def test_canonical_hash():
    assert five.request_hash("a","op","I",1000)==five.request_hash("a","other","I",1000)
    assert five.request_hash("a","op","I",1000)!=five.request_hash("a","op","I",1001)
    assert five.request_hash("a","op","I",1000)!=five.request_hash("a","op","J",1000)
    assert len(five.request_hash("a","op","I",1000))==64


def test_concurrent_reserve_and_restart(tmp_path):
    path=tmp_path/"db.sqlite"
    with sqlite3.connect(path) as conn: five.initialize(conn)
    conn.close()
    gate=Barrier(2)
    args=("a","op","INV-1",1000)
    def claim():
        conn=sqlite3.connect(path,timeout=5)
        try:
            gate.wait(timeout=5)
            return five.reserve(conn,*args)
        finally: conn.close()
    with ThreadPoolExecutor(max_workers=2) as pool:
        f1=pool.submit(claim)
        f2=pool.submit(claim)
        results=[f1.result(timeout=10),f2.result(timeout=10)]
    assert sorted(r.status for r in results)==["pending","reserved"]
    winner=next(r for r in results if r.status=="reserved")
    assert winner.owner and next(r for r in results if r.status=="pending").owner is None
    conn=sqlite3.connect(path)
    try:
        receipt=five.complete(conn,*args,winner.owner)
        assert conn.execute("SELECT count(*) FROM effects").fetchone()[0]==1
    finally: conn.close()
    conn=sqlite3.connect(path)
    try:
        assert five.reserve(conn,*args)==five.Reservation("replay",receipt=receipt)
        assert five.reserve(conn,"a","op","INV-1",2000).status=="conflict"
        assert five.reserve(conn,"b","op","INV-1",1000).status=="reserved"
        with pytest.raises(ValueError): five.complete(conn,*args,winner.owner)
        assert conn.execute("SELECT count(*) FROM effects").fetchone()[0]==1
    finally: conn.close()


def test_wrong_owner_digest_and_rollback():
    conn=sqlite3.connect(":memory:")
    try:
        five.initialize(conn)
        args=("a","op","INV-1",1000)
        claim=five.reserve(conn,*args)
        for bad in [(*args,"bad-owner"), ("a","op","INV-1",2000,claim.owner)]:
            with pytest.raises(ValueError): five.complete(conn,*bad)
        assert five.reserve(conn,*args).status=="pending"
        assert conn.execute("SELECT count(*) FROM effects").fetchone()[0]==0
        conn.execute("CREATE TRIGGER reject_effect BEFORE INSERT ON effects BEGIN SELECT RAISE(ABORT,'simulated failure'); END")
        with pytest.raises(sqlite3.IntegrityError): five.complete(conn,*args,claim.owner)
        assert five.reserve(conn,*args).status=="pending"
        assert conn.execute("SELECT count(*) FROM effects").fetchone()[0]==0
        conn.execute("DROP TRIGGER reject_effect")
        receipt=five.complete(conn,*args,claim.owner)
        assert five.reserve(conn,*args).receipt==receipt
        assert conn.execute("SELECT count(*) FROM effects").fetchone()[0]==1
    finally: conn.close()
