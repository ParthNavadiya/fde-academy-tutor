import asyncio


async def gated_worker(started, release, events):
    try:
        started.set()
        await release.wait()
        return "worker completed"
    finally:
        events.append("worker cleaned up")


async def fail_after_start(started):
    await started.wait()
    raise ValueError("provider failed")


async def gather_failure():
    started, release = asyncio.Event(), asyncio.Event()
    events = []
    worker = asyncio.create_task(gated_worker(started, release, events))
    try:
        await asyncio.gather(worker, fail_after_start(started))
    except ValueError:
        pending = not worker.done()
        release.set()
        result = await worker
        return pending, result, events
    finally:
        if not worker.done():
            worker.cancel()
            await asyncio.gather(worker, return_exceptions=True)


async def taskgroup_failure():
    started, release = asyncio.Event(), asyncio.Event()
    events = []
    caught = 0
    try:
        async with asyncio.TaskGroup() as group:
            worker = group.create_task(gated_worker(started, release, events))
            group.create_task(fail_after_start(started))
    except* ValueError as group_error:
        caught = len(group_error.exceptions)
    return worker.cancelled(), caught, events


async def ordered_results():
    release = asyncio.Event()
    finished = []

    async def first():
        await release.wait()
        finished.append("A")
        return "A"

    async def second():
        finished.append("B")
        release.set()
        return "B"

    result = await asyncio.gather(first(), second())
    return finished, result


async def main():
    finished, result = await ordered_results()
    print("completion:", finished, "gather:", result)
    pending, result, events = await gather_failure()
    print("gather sibling pending:", pending, "|", result, "|", events)
    cancelled, caught, events = await taskgroup_failure()
    print("TaskGroup sibling cancelled:", cancelled, "| errors:", caught, "|", events)


if __name__ == "__main__":
    asyncio.run(main())
