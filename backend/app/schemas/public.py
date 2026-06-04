import uuid
from decimal import Decimal

from pydantic import field_validator

from app.db.models import CouponValueType
from app.schemas.common import MoneyOut, StrictSchema
from app.services.pricing import validate_money


class PublicProductResponse(StrictSchema):
    id: uuid.UUID
    name: str
    description: str
    image_url: str
    price: MoneyOut


class ResellerPurchaseRequest(StrictSchema):
    reseller_price: Decimal

    @field_validator("reseller_price")
    @classmethod
    def valid_reseller_price(cls, value: Decimal) -> Decimal:
        return validate_money(value, "reseller_price")


class CustomerPurchaseRequest(StrictSchema):
    pass


class PurchaseResponse(StrictSchema):
    product_id: uuid.UUID
    final_price: MoneyOut
    value_type: CouponValueType
    value: str
