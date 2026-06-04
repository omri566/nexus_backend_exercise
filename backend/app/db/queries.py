import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Coupon, Product, Purchase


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


def get_purchase_for_product(session: Session, product_id: uuid.UUID) -> Purchase | None:
    return session.scalar(select(Purchase).where(Purchase.product_id == product_id))
