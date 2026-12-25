def approval_route(quantity, unit_cents):
    """Deterministic business rule; high totals must receive finance review."""
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("quantity must be a positive integer")
    if type(unit_cents) is not int or unit_cents < 0:
        raise ValueError("unit price must be non-negative integer cents")
    total = quantity * unit_cents
    return "finance_review" if total >= 5000 else "standard_review"


def test_standard():
    # Arrange
    quantity, unit_cents = 2, 2499
    # Act
    actual = approval_route(quantity, unit_cents)
    # Assert
    assert actual == "standard_review"


def test_exact_threshold_regression():
    # A previous > instead of >= rule incorrectly routed exactly 5000.
    assert approval_route(2, 2500) == "finance_review"


def test_above_threshold():
    assert approval_route(1, 5001) == "finance_review"


def test_invalid_quantity():
    try:
        approval_route(0, 2500)
    except ValueError as error:
        assert str(error) == "quantity must be a positive integer"
    else:
        raise AssertionError("expected ValueError")


if __name__ == "__main__":
    for test in (test_standard, test_exact_threshold_regression,
                 test_above_threshold, test_invalid_quantity):
        test()
        print(f"PASS {test.__name__}")
    print("4 tests passed; no external dependencies")
