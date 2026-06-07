import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Coupon, CouponValueType, Product, ProductType, Purchase


def list_available_products(session: Session) -> list[tuple[Product, Coupon]]:
    statement = (
        select(Product, Coupon)
        .join(Coupon, Coupon.product_id == Product.id)
        .outerjoin(Purchase, Purchase.product_id == Product.id)
        .where(Purchase.id.is_(None))
        .order_by(Product.created_at.desc(), Product.id)
    )
    return list(session.execute(statement).tuples())


def get_available_product(session: Session, product_id: uuid.UUID) -> tuple[Product, Coupon] | None:
    statement = (
        select(Product, Coupon)
        .join(Coupon, Coupon.product_id == Product.id)
        .outerjoin(Purchase, Purchase.product_id == Product.id)
        .where(Product.id == product_id, Purchase.id.is_(None))
    )
    return session.execute(statement).tuples().one_or_none()


def list_admin_products(session: Session) -> list[tuple[Product, Coupon, Purchase | None]]:
    statement = (
        select(Product, Coupon, Purchase)
        .join(Coupon, Coupon.product_id == Product.id)
        .outerjoin(Purchase, Purchase.product_id == Product.id)
        .order_by(Product.created_at.desc(), Product.id)
    )
    return list(session.execute(statement).tuples())


def get_admin_product(
    session: Session, product_id: uuid.UUID
) -> tuple[Product, Coupon, Purchase | None] | None:
    statement = (
        select(Product, Coupon, Purchase)
        .join(Coupon, Coupon.product_id == Product.id)
        .outerjoin(Purchase, Purchase.product_id == Product.id)
        .where(Product.id == product_id)
    )
    return session.execute(statement).tuples().one_or_none()


def lock_product(session: Session, product_id: uuid.UUID) -> Product | None:
    statement = select(Product).where(Product.id == product_id).with_for_update(of=Product)
    return session.scalar(statement)


def get_coupon(session: Session, product_id: uuid.UUID) -> Coupon | None:
    return session.get(Coupon, product_id)


def create_coupon_product(
    session: Session,
    *,
    product_type: ProductType,
    name: str,
    description: str,
    image_url: str,
    cost_price: Decimal,
    margin_percentage: Decimal,
    value_type: CouponValueType,
    value: str,
) -> tuple[Product, Coupon]:
    product = Product(
        type=product_type.value,
        name=name,
        description=description,
        image_url=image_url,
    )
    coupon = Coupon(
        cost_price=cost_price,
        margin_percentage=margin_percentage,
        value_type=value_type.value,
        value=value,
    )
    product.coupon = coupon
    session.add(product)
    session.flush()
    return product, coupon


def apply_coupon_update(
    product: Product,
    coupon: Coupon,
    fields: dict[str, Any],
    *,
    normalized_value: str,
) -> None:
    for field in ("name", "description", "image_url"):
        if field in fields:
            value = fields[field]
            setattr(product, field, str(value) if field == "image_url" else value)

    if "value_type" in fields:
        coupon.value_type = fields["value_type"].value
    if "value" in fields or "value_type" in fields:
        coupon.value = normalized_value
    if "cost_price" in fields:
        coupon.cost_price = fields["cost_price"]
    if "margin_percentage" in fields:
        coupon.margin_percentage = fields["margin_percentage"]

    if fields:
        product.updated_at = datetime.now(UTC)


def delete_product(session: Session, product: Product) -> None:
    session.delete(product)


def flush(session: Session) -> None:
    session.flush()
