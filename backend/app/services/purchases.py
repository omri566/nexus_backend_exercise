import logging
import uuid
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import (
    product_already_sold,
    product_not_found,
    reseller_price_too_low,
)
from app.db import queries
from app.db.models import CouponValueType, Purchase, PurchaseChannel
from app.services.pricing import calculate_minimum_sell_price

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PurchaseResult:
    product_id: uuid.UUID
    final_price: Decimal
    value_type: CouponValueType
    value: str


def purchase_product(
    session: Session,
    product_id: uuid.UUID,
    channel: PurchaseChannel,
    reseller_price: Decimal | None = None,
) -> PurchaseResult:
    try:
        with session.begin():
            product = queries.lock_product(session, product_id)
            if product is None:
                raise product_not_found()
            coupon = queries.get_coupon(session, product_id)
            if coupon is None:
                raise product_not_found()
            if queries.get_purchase_for_product(session, product_id) is not None:
                raise product_already_sold()

            minimum_price = calculate_minimum_sell_price(
                coupon.cost_price, coupon.margin_percentage
            )
            if channel == PurchaseChannel.RESELLER:
                if reseller_price is None or reseller_price < minimum_price:
                    raise reseller_price_too_low()
                final_price = reseller_price
            else:
                final_price = minimum_price

            purchase = Purchase(
                product_id=product_id,
                channel=channel.value,
                minimum_sell_price_at_purchase=minimum_price,
                final_price=final_price,
            )
            session.add(purchase)
            session.flush()
            result = PurchaseResult(
                product_id=product_id,
                final_price=final_price,
                value_type=CouponValueType(coupon.value_type),
                value=coupon.value,
            )
    except IntegrityError as error:
        constraint_name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if constraint_name == "uq_purchases_product_id":
            raise product_already_sold() from error
        raise

    logger.info("Purchase succeeded product_id=%s channel=%s", product_id, channel.value)
    return result
