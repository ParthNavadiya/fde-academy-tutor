import pytest


def shipping_fee(total_cents):
    if type(total_cents) is not int or total_cents < 0:
        raise ValueError("non-negative integer cents required")
    return 0 if total_cents >= 5000 else 400


@pytest.mark.parametrize("total, expected", [
    (0, 400), (4999, 400), (5000, 0), (5001, 0)
])
def test_shipping_boundary(total, expected):
    assert shipping_fee(total) == expected


@pytest.mark.parametrize("bad", [-1, "5000", True])
def test_invalid_total(bad):
    with pytest.raises(ValueError, match="non-negative integer cents"):
        shipping_fee(bad)
