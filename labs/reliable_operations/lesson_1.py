class InvalidRequest(ValueError):
    pass


class FakeReader:
    def __init__(self, outcomes):
        self.outcomes = iter(outcomes)
        self.calls = 0

    def read(self):
        self.calls += 1
        outcome = next(self.outcomes)
        if outcome == "timeout":
            raise TimeoutError("temporary read failure")
        if outcome == "invalid":
            raise InvalidRequest("invalid request")
        return "document"


def read_with_retry(reader, max_attempts=3):
    """Classification and attempt count only; timing policy is lesson 2."""
    if type(max_attempts) is not int or not 1 <= max_attempts <= 10:
        raise ValueError("max_attempts must be 1 to 10")
    for attempt in range(1, max_attempts + 1):
        try:
            return reader.read()
        except (TimeoutError, ConnectionError):
            if attempt == max_attempts:
                raise


class FakeWriteService:
    def __init__(self):
        self.committed = {}
        self.effects = 0

    def submit(self, operation_id):
        # Simulates a committed write whose acknowledgement was lost.
        self.effects += 1
        self.committed[operation_id] = "committed"
        raise TimeoutError("acknowledgement lost")

    def status(self, operation_id):
        return self.committed.get(operation_id, "unknown")


if __name__ == "__main__":
    reader = FakeReader(["timeout", "timeout", "ok"])
    print("read:", read_with_retry(reader), "| calls:", reader.calls)
    reader = FakeReader(["invalid", "ok"])
    try:
        read_with_retry(reader)
    except InvalidRequest:
        print("invalid input rejected | calls:", reader.calls)
    writer = FakeWriteService()
    try:
        writer.submit("op-1")
    except TimeoutError:
        print("write status:", writer.status("op-1"), "| effects:", writer.effects)
