def document_ids():
    yield "A"
    yield "B"


def tracked(events):
    try:
        events.append("opened")
        yield "first"
        yield "second"
    finally:
        events.append("closed")


if __name__ == "__main__":
    values = ["A", "B"]
    a, b = iter(values), iter(values)
    print("separate iterators:", next(a), next(b))
    print("next A:", next(a))
    print("default:", next(a, "<end>"))
    try:
        next(a)
    except StopIteration:
        print("StopIteration")
    stream = document_ids()
    print("iterator is self:", iter(stream) is stream)
    print("consume once:", list(stream))
    print("exhausted:", list(stream))
    print("fresh:", list(document_ids()))
    events = []
    resource = tracked(events)
    print("before:", events)
    print("yield:", next(resource), events)
    resource.close()
    print("after close:", events)
