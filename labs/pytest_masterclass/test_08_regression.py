import pytest


def can_suggest(priority, trusted, sensitive):
    # Regression: never suggest automatically if sensitive.
    return priority == "low" and trusted is True and sensitive is False


@pytest.mark.parametrize("priority,trusted,sensitive,expected", [
    ("low", True, False, True),
    ("high", True, False, False),
    ("low", False, False, False),
    ("low", True, True, False),
    ("unknown", True, False, False),
])
def test_decision_policy(priority, trusted, sensitive, expected):
    assert can_suggest(priority, trusted, sensitive) is expected


def test_sensitive_ticket_regression():
    # A specific bug report becomes a permanent test.
    assert can_suggest("low", True, True) is False
