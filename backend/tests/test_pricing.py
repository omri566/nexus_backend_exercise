from decimal import Decimal

import pytest

from app.services.pricing import calculate_minimum_sell_price


def test_minimum_price_rounds_up_to_nearest_cent():
    result = calculate_minimum_sell_price(Decimal("10.00"), Decimal("33.3333"))

    assert result == Decimal("13.34")


@pytest.mark.parametrize(
    ("cost_price", "margin_percentage"),
    [
        (Decimal("-0.01"), Decimal("1")),
        (Decimal("1.001"), Decimal("1")),
        (Decimal("1"), Decimal("-0.0001")),
        (Decimal("1"), Decimal("1.00001")),
    ],
)
def test_minimum_price_rejects_invalid_decimal_values(cost_price, margin_percentage):
    with pytest.raises(ValueError):
        calculate_minimum_sell_price(cost_price, margin_percentage)
