from itertools import islice


def iter_nonblank(records, seen):
    for text in records:
        seen.append(text)
        if isinstance(text, str) and text.strip():
            yield text.strip()


def batches(items, size: int):
    if type(size) is not int or size <= 0:
        raise ValueError("positive integer batch size required")
    iterator = iter(items)
    while batch := tuple(islice(iterator, size)):
        yield batch


if __name__ == "__main__":
    seen = []
    stream = iter_nonblank([" A ", " ", "B", "C"], seen)
    print("before:", seen)
    print("first:", next(stream), "seen:", seen)
    print("second:", next(stream), "seen:", seen)
    print("remaining:", list(stream), "seen:", seen)
    print("batches:", list(batches(range(5), 2)))
    print("empty:", list(batches([], 2)))
    try:
        list(batches(range(5), 0))
    except ValueError as error:
        print("rejected:", error)
