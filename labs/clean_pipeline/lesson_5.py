from functools import wraps
from inspect import signature
from typing import ParamSpec, TypeVar, Callable

P = ParamSpec("P")
R = TypeVar("R")


def requires_text(min_length: int):
    if type(min_length) is not int or min_length <= 0:
        raise ValueError("positive integer min_length required")

    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        sig = signature(function)
        if "text" not in sig.parameters:
            raise TypeError("decorated function must declare text")

        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            text = bound.arguments["text"]
            if not isinstance(text, str) or len(text.strip()) < min_length:
                raise ValueError(f"text requires {min_length} characters after stripping")
            return function(*args, **kwargs)
        return wrapper
    return decorate


@requires_text(3)
def summarize(text: str, *, prefix: str = "Review") -> str:
    """Return a local word-count summary."""
    return f"{prefix}: {len(text.split())} words"


if __name__ == "__main__":
    print("positional:", summarize("one two"))
    print("keyword:", summarize(text="one two", prefix="Result"))
    print("name:", summarize.__name__)
    print("signature:", signature(summarize))
    print("doc:", summarize.__doc__)
    for args, kwargs in [((" ",), {}), ((), {}), (("one",), {"text": "two"})]:
        try:
            summarize(*args, **kwargs)
        except (ValueError, TypeError) as error:
            print(type(error).__name__ + ":", error)
