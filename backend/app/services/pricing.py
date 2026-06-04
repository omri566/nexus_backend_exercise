from decimal import ROUND_CEILING, Decimal

from pydantic import AnyHttpUrl, TypeAdapter, ValidationError

from app.db.models import CouponValueType

CENT = Decimal("0.01")
MAX_MONEY = Decimal("9999999999.99")
MAX_MARGIN_PERCENTAGE = Decimal("999.9999")
HTTP_URL_ADAPTER = TypeAdapter(AnyHttpUrl)


def _decimal_places(value: Decimal) -> int:
    return max(-value.as_tuple().exponent, 0)


def validate_money(value: Decimal, field_name: str) -> Decimal:
    if value < 0:
        raise ValueError(f"{field_name} must be non-negative")
    if value > MAX_MONEY:
        raise ValueError(f"{field_name} exceeds supported maximum")
    if _decimal_places(value) > 2:
        raise ValueError(f"{field_name} must have at most 2 decimal places")
    return value


def validate_margin_percentage(value: Decimal) -> Decimal:
    if value < 0:
        raise ValueError("margin_percentage must be non-negative")
    if value > MAX_MARGIN_PERCENTAGE:
        raise ValueError("margin_percentage exceeds supported maximum")
    if _decimal_places(value) > 4:
        raise ValueError("margin_percentage must have at most 4 decimal places")
    return value


def calculate_minimum_sell_price(cost_price: Decimal, margin_percentage: Decimal) -> Decimal:
    validate_money(cost_price, "cost_price")
    validate_margin_percentage(margin_percentage)
    price = cost_price * (Decimal("1") + margin_percentage / Decimal("100"))
    rounded = price.quantize(CENT, rounding=ROUND_CEILING)
    return validate_money(rounded, "minimum_sell_price")


def validate_coupon_value(value_type: CouponValueType | str, value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("value must not be blank")
    if value_type == CouponValueType.IMAGE or value_type == CouponValueType.IMAGE.value:
        try:
            return str(HTTP_URL_ADAPTER.validate_python(value))
        except ValidationError as error:
            raise ValueError("IMAGE coupon value must be an HTTP or HTTPS URL") from error
    return value
