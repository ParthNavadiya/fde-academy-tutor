import asyncio


async def fetch(events, started, release):
    events.append("fetch started")
    started.set()
    await release.wait()
    events.append("fetch resumed")
    return "document"


async def main():
    events = []
    started, release = asyncio.Event(), asyncio.Event()
    coroutine = fetch(events, started, release)
    print("after coroutine creation:", events)
    task = asyncio.create_task(coroutine)
    await started.wait()
    events.append("other work while fetch waits")
    print("while suspended:", events)
    release.set()
    result = await task
    print("result:", result)
    print("after awaiting task:", events)


if __name__ == "__main__":
    asyncio.run(main())
