import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Purchase, PurchaseChannel


def get_purchase_for_product(session: Session, product_id: uuid.UUID) -> Purchase | None:
    return session.scalar(select(Purchase).where(Purchase.product_id == product_id))


def create_purchase(
    session: Session,
    *,
    product_id: uuid.UUID,
    channel: PurchaseChannel,
    minimum_sell_price_at_purchase: Decimal,
    final_price: Decimal,
) -> Purchase:
    purchase = Purchase(
        product_id=product_id,
        channel=channel.value,
        minimum_sell_price_at_purchase=minimum_sell_price_at_purchase,
        final_price=final_price,
    )
    session.add(purchase)
    session.flush()
    return purchase
