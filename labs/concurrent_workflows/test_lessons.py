import asyncio
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context

import pytest

from labs.concurrent_workflows import lesson_1 as l1, lesson_2 as l2, lesson_3 as l3
from labs.concurrent_workflows import lesson_4 as l4, lesson_5 as l5, lesson_6 as l6


@pytest.mark.parametrize("count",[0,1,2,3,5])
@pytest.mark.parametrize("concurrent",[False,True])
def test_batch_overlap(count,concurrent):
    ids=[str(i) for i in range(count)]
    result,peak,active=asyncio.run(l1.run_batch(ids,concurrent=concurrent))
    assert result == [f"reviewed:{i}" for i in ids]
    assert peak == (count if concurrent else min(count,1))
    assert active == 0


def test_retriever_cleanup_on_cancellation(monkeypatch):
    async def check():
        entered=asyncio.Event()
        async def wait(_):
            entered.set()
            await asyncio.Event().wait()
        monkeypatch.setattr(l1.asyncio,"sleep",wait)
        provider=l1.FakeRetriever()
        task=asyncio.create_task(provider.retrieve("A"))
        await entered.wait()
        assert provider.active == 1
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert provider.active == 0
    asyncio.run(check())


def test_lazy_coroutine_and_release():
    async def check():
        events=[]
        started,release=asyncio.Event(),asyncio.Event()
        coro=l2.fetch(events,started,release)
        assert events == []
        task=asyncio.create_task(coro)
        await started.wait()
        assert events == ["fetch started"]
        assert not task.done()
        events.append("other work")
        release.set()
        assert await task == "document"
        assert events == ["fetch started","other work","fetch resumed"]
    asyncio.run(check())


def test_two_independent_coroutines():
    async def check():
        events_a,events_b=[],[]
        start_a,start_b,release_a,release_b=(asyncio.Event() for _ in range(4))
        a=asyncio.create_task(l2.fetch(events_a,start_a,release_a))
        b=asyncio.create_task(l2.fetch(events_b,start_b,release_b))
        await asyncio.gather(start_a.wait(),start_b.wait())
        release_b.set()
        assert await b == "document"
        assert not a.done()
        release_a.set()
        assert await a == "document"
        assert events_a == events_b == ["fetch started","fetch resumed"]
    asyncio.run(check())


@pytest.mark.parametrize("limit",[1,2,3,5,8])
@pytest.mark.parametrize("count",[0,1,5])
def test_bounded_concurrency(limit,count):
    ids=list(range(count))
    result,peak,active=asyncio.run(l3.bounded_reviews(ids,limit))
    assert result == [f"reviewed:{i}" for i in ids]
    assert peak == min(count,limit)
    assert active == 0


@pytest.mark.parametrize("limit",[0,-1,True,False,1.5,"2",None])
def test_invalid_limit(limit):
    with pytest.raises(ValueError):
        asyncio.run(l3.bounded_reviews([1],limit))


@pytest.mark.parametrize("failure",[False,True])
def test_semaphore_release_and_cleanup(monkeypatch,failure):
    async def check():
        entered=asyncio.Event()
        release=asyncio.Event()
        async def wait(_):
            entered.set()
            await release.wait()
            if failure:
                raise RuntimeError("synthetic failure")
        monkeypatch.setattr(l3.asyncio,"sleep",wait)
        semaphore=asyncio.Semaphore(1)
        counter=l3.Counter()
        task=asyncio.create_task(l3.retrieve("A",semaphore,counter))
        await entered.wait()
        assert semaphore.locked()
        assert counter.active == 1
        if failure:
            release.set()
            with pytest.raises(RuntimeError):
                await task
        else:
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        assert not semaphore.locked()
        assert counter.active == 0
    asyncio.run(check())


def test_thread_offload():
    assert asyncio.run(l3.offload_thread()) is True


def test_gather_order():
    finished,results=asyncio.run(l4.ordered_results())
    assert finished == ["B","A"]
    assert results == ["A","B"]


def test_gather_propagates_without_cancelling_sibling():
    pending,result,events=asyncio.run(l4.gather_failure())
    assert pending is True
    assert result == "worker completed"
    assert events == ["worker cleaned up"]


def test_taskgroup_owns_cancellation_cleanup():
    cancelled,caught,events=asyncio.run(l4.taskgroup_failure())
    assert cancelled is True
    assert caught == 1
    assert events == ["worker cleaned up"]


def test_gather_return_exceptions():
    async def good(): return "ok"
    async def bad(): raise ValueError("bad")
    async def check():
        results=await asyncio.gather(good(),bad(),return_exceptions=True)
        assert results[0] == "ok"
        assert isinstance(results[1],ValueError)
    asyncio.run(check())


def test_explicit_cancel():
    events,cancelled=asyncio.run(l5.cancel_demo())
    assert events == ["opened","cancelled","closed"]
    assert cancelled is True


def test_timeout_scope():
    status,events=asyncio.run(l5.deadline_demo())
    assert status == "timeout"
    assert events == ["opened","cancelled","closed"]


def test_cancel_before_start_no_acquisition():
    async def check():
        events=[]
        task=asyncio.create_task(l5.pending_review(asyncio.Event(),events))
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert events == []
    asyncio.run(check())


def test_cancelled_error_is_baseexception():
    assert issubclass(asyncio.CancelledError,BaseException)
    assert not issubclass(asyncio.CancelledError,Exception)


def test_thread_worker_identity_and_sum():
    assert l6.thread_demo() == (True,499500)


def test_process_worker_identity_and_sums():
    assert l6.process_demo() == (True,[499500,1999000])


@pytest.mark.parametrize("executor",[ThreadPoolExecutor,ProcessPoolExecutor])
def test_executor_result(executor):
    kwargs={"mp_context":get_context("spawn")} if executor is ProcessPoolExecutor else {}
    with executor(max_workers=1,**kwargs) as pool:
        assert pool.submit(sum,range(10)).result() == 45
