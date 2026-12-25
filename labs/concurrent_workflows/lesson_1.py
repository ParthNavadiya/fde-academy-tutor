import asyncio


class FakeRetriever:
    def __init__(self):
        self.active = 0
        self.peak = 0

    async def retrieve(self, document_id: str) -> str:
        self.active += 1
        self.peak = max(self.peak, self.active)
        try:
            await asyncio.sleep(0)  # Cooperative simulated I/O, not real latency.
            return f"reviewed:{document_id}"
        finally:
            self.active -= 1


async def run_batch(ids, *, concurrent: bool):
    provider = FakeRetriever()
    if concurrent:
        results = await asyncio.gather(*(provider.retrieve(i) for i in ids))
    else:
        results = [await provider.retrieve(i) for i in ids]
    return results, provider.peak, provider.active


async def main():
    for concurrent in (False, True):
        results, peak, active = await run_batch(["A", "B", "C"], concurrent=concurrent)
        print("concurrent" if concurrent else "sequential", results)
        print("peak:", peak, "active after:", active)


if __name__ == "__main__":
    asyncio.run(main())
