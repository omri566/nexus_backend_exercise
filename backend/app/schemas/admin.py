import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import AnyHttpUrl, Field, field_validator, model_validator

from app.db.models import CouponValueType, ProductType
from app.schemas.common import DecimalOut, MoneyOut, StrictSchema
from app.services.pricing import (
    validate_coupon_value,
    validate_margin_percentage,
    validate_money,
)


class AdminProductCreate(StrictSchema):
    type: ProductType
    name: str = Field(min_length=1)
    description: str
    image_url: AnyHttpUrl
    cost_price: Decimal
    margin_percentage: Decimal
    value_type: CouponValueType
    value: str

    @field_validator("name", "value")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("cost_price")
    @classmethod
    def valid_cost_price(cls, value: Decimal) -> Decimal:
        return validate_money(value, "cost_price")

    @field_validator("margin_percentage")
    @classmethod
    def valid_margin(cls, value: Decimal) -> Decimal:
        return validate_margin_percentage(value)

    @model_validator(mode="after")
    def valid_coupon_value(self) -> "AdminProductCreate":
        self.value = validate_coupon_value(self.value_type, self.value)
        return self


class AdminProductPatch(StrictSchema):
    name: str | None = None
    description: str | None = None
    image_url: AnyHttpUrl | None = None
    cost_price: Decimal | None = None
    margin_percentage: Decimal | None = None
    value_type: CouponValueType | None = None
    value: str | None = None

    @field_validator("name", "value")
    @classmethod
    def optional_text_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("cost_price")
    @classmethod
    def valid_cost_price(cls, value: Decimal | None) -> Decimal | None:
        return None if value is None else validate_money(value, "cost_price")

    @field_validator("margin_percentage")
    @classmethod
    def valid_margin(cls, value: Decimal | None) -> Decimal | None:
        return None if value is None else validate_margin_percentage(value)


class AdminProductResponse(StrictSchema):
    id: uuid.UUID
    type: ProductType
    name: str
    description: str
    image_url: str
    cost_price: MoneyOut
    margin_percentage: DecimalOut
    minimum_sell_price: MoneyOut
    value_type: CouponValueType
    has_value: bool
    sold_at: datetime | None
    created_at: datetime
    updated_at: datetime


def changed_fields(model: AdminProductPatch) -> dict[str, Any]:
    return model.model_dump(exclude_unset=True, exclude_none=True)
