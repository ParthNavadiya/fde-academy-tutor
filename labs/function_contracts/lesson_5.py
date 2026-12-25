LABEL = "global"


def scope_example():
    label = "enclosing"
    def inner():
        local = "local"
        return local, label, LABEL, len([1, 2])
    return inner()


def make_counter(start: int = 0):
    count = start
    def increment():
        nonlocal count
        count += 1
        return count
    return increment


def make_minimum(limit: int):
    def allowed(amount: int) -> bool:
        return amount >= limit
    return allowed


def late_binding_examples(amount: int):
    bad = [lambda value: value >= limit for limit in (100, 500)]
    good = [lambda value, limit=limit: value >= limit for limit in (100, 500)]
    return [check(amount) for check in bad], [check(amount) for check in good]


def broken_counter():
    count = 0
    def increment():
        count += 1  # No nonlocal: count is considered local.
        return count
    return increment


if __name__ == "__main__":
    print("LEGB:", scope_example())
    a, b = make_counter(), make_counter()
    print("counters:", a(), a(), b())
    print("minimum:", make_minimum(100)(300), make_minimum(500)(300))
    print("late binding:", late_binding_examples(300))
    try:
        broken_counter()()
    except UnboundLocalError:
        print("missing nonlocal rejected")
