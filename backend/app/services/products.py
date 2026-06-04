import uuid
from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import (
    coupon_value_already_exists,
    product_already_sold,
    product_not_found,
    validation_error,
)
from app.db import queries
from app.db.models import Coupon, Product
from app.schemas.admin import AdminProductCreate, AdminProductPatch, changed_fields
from app.services.pricing import calculate_minimum_sell_price, validate_coupon_value

PROTECTED_SOLD_FIELDS = {"cost_price", "margin_percentage", "value_type", "value"}


def _raise_integrity_error(error: IntegrityError) -> None:
    constraint_name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
    if constraint_name == "uq_coupons_value_type_value":
        raise coupon_value_already_exists() from error
    raise error


def _validate_calculated_price(cost_price, margin_percentage) -> None:
    try:
        calculate_minimum_sell_price(cost_price, margin_percentage)
    except ValueError as error:
        raise validation_error(str(error)) from error


def create_coupon(session: Session, data: AdminProductCreate) -> tuple[Product, Coupon]:
    _validate_calculated_price(data.cost_price, data.margin_percentage)
    product = Product(
        type=data.type.value,
        name=data.name,
        description=data.description,
        image_url=str(data.image_url),
    )
    coupon = Coupon(
        cost_price=data.cost_price,
        margin_percentage=data.margin_percentage,
        value_type=data.value_type.value,
        value=data.value,
    )
    product.coupon = coupon
    try:
        with session.begin():
            session.add(product)
            session.flush()
    except IntegrityError as error:
        _raise_integrity_error(error)
    return product, coupon


def update_coupon(
    session: Session, product_id: uuid.UUID, data: AdminProductPatch
) -> tuple[Product, Coupon, object | None]:
    fields = changed_fields(data)
    try:
        with session.begin():
            product = queries.lock_product(session, product_id)
            if product is None:
                raise product_not_found()
            coupon = queries.get_coupon(session, product_id)
            purchase = queries.get_purchase_for_product(session, product_id)
            if coupon is None:
                raise product_not_found()
            if purchase is not None and PROTECTED_SOLD_FIELDS.intersection(fields):
                raise product_already_sold(
                    "Sold products cannot have price or coupon value changed"
                )

            for field in ("name", "description", "image_url"):
                if field in fields:
                    value = fields[field]
                    setattr(product, field, str(value) if field == "image_url" else value)

            new_value_type = fields.get("value_type", coupon.value_type)
            new_value = fields.get("value", coupon.value)
            normalized_value = validate_coupon_value(new_value_type, new_value)
            if "value_type" in fields:
                coupon.value_type = fields["value_type"].value
            if "value" in fields or "value_type" in fields:
                coupon.value = normalized_value
            if "cost_price" in fields:
                coupon.cost_price = fields["cost_price"]
            if "margin_percentage" in fields:
                coupon.margin_percentage = fields["margin_percentage"]

            _validate_calculated_price(coupon.cost_price, coupon.margin_percentage)
            if fields:
                product.updated_at = datetime.now(UTC)
            session.flush()
    except IntegrityError as error:
        _raise_integrity_error(error)
    return product, coupon, purchase


def delete_coupon(session: Session, product_id: uuid.UUID) -> None:
    with session.begin():
        product = queries.lock_product(session, product_id)
        if product is None:
            raise product_not_found()
        if queries.get_purchase_for_product(session, product_id) is not None:
            raise product_already_sold("Sold products cannot be deleted")
        session.delete(product)
