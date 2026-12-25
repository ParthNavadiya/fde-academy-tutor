def invoice_total(quantity, unit_cents):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("quantity must be positive integer")
    if type(unit_cents) is not int or unit_cents < 0:
        raise ValueError("unit price must be non-negative integer cents")
    return quantity * unit_cents


def test_invoice_total():
    # Arrange
    quantity, unit_cents = 3, 2500
    # Act
    actual = invoice_total(quantity, unit_cents)
    # Assert
    assert actual == 7500


def test_free_item():
    assert invoice_total(2, 0) == 0
