from decimal import Decimal

import pytest

from utils.validators import calculate_total, is_valid_role


def test_calculate_total():
    assert calculate_total(Decimal("25000.00"), 2) == Decimal("50000.00")


def test_zero_quantity_raises_error():
    with pytest.raises(ValueError):
        calculate_total(Decimal("100"), 0)


def test_negative_quantity_raises_error():
    with pytest.raises(ValueError):
        calculate_total(Decimal("100"), -3)


def test_negative_price_raises_error():
    with pytest.raises(ValueError):
        calculate_total(Decimal("-5"), 1)


def test_valid_roles():
    assert is_valid_role("admin")
    assert is_valid_role("user")


def test_invalid_roles():
    assert not is_valid_role("root")
    assert not is_valid_role("")