import asyncio
import math


def positive_seconds(value):
    return type(value) in (int, float) and 0 < value <= 60 and math.isfinite(value)


async def retry_read(read, *, max_attempts=3, attempt_timeout=1.0,
                     total_timeout=5.0, pause=asyncio.sleep):
    """For a safe/idempotent read with known transient failure categories only."""
    if type(max_attempts) is not int or not 1 <= max_attempts <= 10:
        raise ValueError("max_attempts must be 1 to 10")
    if not positive_seconds(attempt_timeout) or not positive_seconds(total_timeout):
        raise ValueError("timeouts must be finite positive seconds up to 60")
    async with asyncio.timeout(total_timeout):
        for attempt in range(1, max_attempts + 1):
            try:
                async with asyncio.timeout(attempt_timeout):
                    return await read()
            except (TimeoutError, ConnectionError):
                if attempt == max_attempts:
                    raise
            # Deliberately deterministic; lesson 4 adds full jitter and budget math.
            delay = min(0.1 * 2 ** (attempt - 1), 0.4)
            await pause(delay)


class FakeReader:
    def __init__(self, outcomes):
        self.outcomes = iter(outcomes)
        self.calls = 0

    async def read(self):
        self.calls += 1
        outcome = next(self.outcomes)
        if outcome == "transient":
            raise ConnectionError("dependency unavailable")
        if outcome == "invalid":
            raise ValueError("invalid input")
        if outcome == "hang":
            await asyncio.Event().wait()
        return "document"


async def main():
    delays = []

    async def record(delay):
        delays.append(delay)
        await asyncio.sleep(0)

    reader = FakeReader(["transient", "transient", "ok"])
    result = await retry_read(reader.read, pause=record)
    print("result:", result, "| calls:", reader.calls, "| backoff:", delays)
    reader = FakeReader(["invalid", "ok"])
    try:
        await retry_read(reader.read, pause=record)
    except ValueError:
        print("permanent error | calls:", reader.calls)
    reader = FakeReader(["hang", "ok"])
    result = await retry_read(reader.read, attempt_timeout=0.01, pause=record)
    print("attempt timeout recovered:", result, "| calls:", reader.calls)


if __name__ == "__main__":
    asyncio.run(main())
