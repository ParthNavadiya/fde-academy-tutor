import asyncio
import threading


class Counter:
    def __init__(self):
        self.active = 0
        self.peak = 0


async def retrieve(item, semaphore, counter):
    async with semaphore:
        counter.active += 1
        counter.peak = max(counter.peak, counter.active)
        try:
            await asyncio.sleep(0)
            return f"reviewed:{item}"
        finally:
            counter.active -= 1


async def bounded_reviews(items, limit):
    if type(limit) is not int or limit < 1:
        raise ValueError("positive integer concurrency limit required")
    semaphore = asyncio.Semaphore(limit)
    counter = Counter()
    results = await asyncio.gather(
        *(retrieve(item, semaphore, counter) for item in items)
    )
    return results, counter.peak, counter.active


async def offload_thread():
    loop_thread = threading.get_ident()
    worker_thread = await asyncio.to_thread(threading.get_ident)
    return loop_thread != worker_thread


async def main():
    results, peak, active = await bounded_reviews(["A", "B", "C", "D", "E"], 2)
    print("results:", results)
    print("peak:", peak, "active after:", active)
    print("offloaded to another thread:", await offload_thread())


if __name__ == "__main__":
    asyncio.run(main())
