from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer

CENT = Decimal("0.01")


def serialize_money(value: Decimal) -> float:
    return float(value.quantize(CENT, rounding=ROUND_HALF_UP))


def serialize_decimal(value: Decimal) -> float:
    return float(value)


MoneyOut = Annotated[
    Decimal,
    PlainSerializer(serialize_money, return_type=float, when_used="json"),
]

DecimalOut = Annotated[
    Decimal,
    PlainSerializer(serialize_decimal, return_type=float, when_used="json"),
]


class StrictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ErrorResponse(BaseModel):
    error_code: str
    message: str
