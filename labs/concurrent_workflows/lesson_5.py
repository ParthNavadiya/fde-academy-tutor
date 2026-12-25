import asyncio


async def pending_review(started, events):
    try:
        events.append("opened")
        started.set()
        await asyncio.Event().wait()
    except asyncio.CancelledError:
        events.append("cancelled")
        raise
    finally:
        events.append("closed")


async def cancel_demo():
    started, events = asyncio.Event(), []
    task = asyncio.create_task(pending_review(started, events))
    await started.wait()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        return events, task.cancelled()


async def deadline_demo():
    started, events = asyncio.Event(), []
    try:
        # Zero budget schedules cancellation at the next event-loop opportunity.
        async with asyncio.timeout(0):
            await pending_review(started, events)
    except TimeoutError:
        return "timeout", events


async def main():
    events, cancelled = await cancel_demo()
    print("cancel:", events, "| task cancelled:", cancelled)
    status, events = await deadline_demo()
    print("deadline:", status, "|", events)


if __name__ == "__main__":
    asyncio.run(main())
