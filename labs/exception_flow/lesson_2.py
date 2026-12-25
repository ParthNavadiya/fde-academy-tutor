def attempt(raw: str, events: list[str], *, fail_after_parse=False):
    try:
        quantity = int(raw)
    except ValueError:
        events.append("except: invalid integer")
        return None
    else:
        events.append(f"else: parsed {quantity}")
        if fail_after_parse:
            raise RuntimeError("downstream failed")
        return quantity
    finally:
        events.append("finally: finished attempt")


if __name__ == "__main__":
    for raw, fail in [("4", False), ("abc", False), ("7", True)]:
        events = []
        try:
            value = attempt(raw, events, fail_after_parse=fail)
        except RuntimeError:
            print("propagated: downstream failed")
        else:
            print("returned:", value)
        print(" -> ".join(events))
