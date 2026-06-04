import uuid
from decimal import Decimal

from sqlalchemy.orm import Session

from app.db.models import Coupon, Product, Purchase, PurchaseChannel
from app.db.session import SessionLocal
from app.services.pricing import calculate_minimum_sell_price

AVAILABLE_STRING_ID = uuid.UUID("10000000-0000-0000-0000-000000000001")
AVAILABLE_IMAGE_ID = uuid.UUID("10000000-0000-0000-0000-000000000002")
SOLD_STRING_ID = uuid.UUID("10000000-0000-0000-0000-000000000003")
AMAZON_IMAGE_URL = (
    "https://images.unsplash.com/photo-1523474253046-8cd2748b5fd2?auto=format&fit=crop&w=800&q=80"
)
COFFEE_IMAGE_URL = (
    "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=800&q=80"
)
SOLD_IMAGE_URL = (
    "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=800&q=80"
)


def _add_coupon(
    session: Session,
    *,
    product_id: uuid.UUID,
    name: str,
    description: str,
    image_url: str,
    cost_price: Decimal,
    margin_percentage: Decimal,
    value_type: str,
    value: str,
) -> Product:
    product = Product(
        id=product_id,
        type="COUPON",
        name=name,
        description=description,
        image_url=image_url,
    )
    product.coupon = Coupon(
        cost_price=cost_price,
        margin_percentage=margin_percentage,
        value_type=value_type,
        value=value,
    )
    session.add(product)
    return product


def seed() -> None:
    statuses: list[tuple[uuid.UUID, str]] = []
    with SessionLocal() as session, session.begin():
        if session.get(Product, AVAILABLE_STRING_ID) is None:
            _add_coupon(
                session,
                product_id=AVAILABLE_STRING_ID,
                name="Amazon $100 Coupon",
                description="Digital Amazon gift card",
                image_url=AMAZON_IMAGE_URL,
                cost_price=Decimal("80.00"),
                margin_percentage=Decimal("25.0000"),
                value_type="STRING",
                value="DEMO-AMAZON-100",
            )
        session.get(Product, AVAILABLE_STRING_ID).image_url = AMAZON_IMAGE_URL
        statuses.append((AVAILABLE_STRING_ID, "available"))

        if session.get(Product, AVAILABLE_IMAGE_ID) is None:
            _add_coupon(
                session,
                product_id=AVAILABLE_IMAGE_ID,
                name="Coffee QR Coupon",
                description="One specialty coffee",
                image_url=COFFEE_IMAGE_URL,
                cost_price=Decimal("4.50"),
                margin_percentage=Decimal("20.0000"),
                value_type="IMAGE",
                value="https://api.qrserver.com/v1/create-qr-code/?size=240x240&data=coffee-demo",
            )
        session.get(Product, AVAILABLE_IMAGE_ID).image_url = COFFEE_IMAGE_URL
        statuses.append((AVAILABLE_IMAGE_ID, "available"))

        if session.get(Product, SOLD_STRING_ID) is None:
            sold = _add_coupon(
                session,
                product_id=SOLD_STRING_ID,
                name="Sold Demo Coupon",
                description="Demonstrates sold-product administration rules",
                image_url=SOLD_IMAGE_URL,
                cost_price=Decimal("20.00"),
                margin_percentage=Decimal("10.0000"),
                value_type="STRING",
                value="DEMO-SOLD-SECRET",
            )
            session.flush()
            minimum_price = calculate_minimum_sell_price(
                sold.coupon.cost_price, sold.coupon.margin_percentage
            )
            session.add(
                Purchase(
                    product_id=SOLD_STRING_ID,
                    channel=PurchaseChannel.CUSTOMER.value,
                    minimum_sell_price_at_purchase=minimum_price,
                    final_price=minimum_price,
                )
            )
        session.get(Product, SOLD_STRING_ID).image_url = SOLD_IMAGE_URL
        statuses.append((SOLD_STRING_ID, "sold"))

    for product_id, status in statuses:
        print(f"{product_id} {status}")


if __name__ == "__main__":
    seed()
