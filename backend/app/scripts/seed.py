import uuid
from decimal import Decimal

from sqlalchemy.orm import Session

from app.db.models import Coupon, Product, Purchase, PurchaseChannel
from app.db.session import SessionLocal
from app.services.pricing import calculate_minimum_sell_price

AVAILABLE_STRING_ID = uuid.UUID("10000000-0000-0000-0000-000000000001")
AVAILABLE_IMAGE_ID = uuid.UUID("10000000-0000-0000-0000-000000000002")
SOLD_STRING_ID = uuid.UUID("10000000-0000-0000-0000-000000000003")
STREAMING_ID = uuid.UUID("10000000-0000-0000-0000-000000000004")
GAMING_ID = uuid.UUID("10000000-0000-0000-0000-000000000005")
CINEMA_ID = uuid.UUID("10000000-0000-0000-0000-000000000006")
GROCERY_ID = uuid.UUID("10000000-0000-0000-0000-000000000007")
AMAZON_IMAGE_URL = (
    "https://images.unsplash.com/photo-1523474253046-8cd2748b5fd2?auto=format&fit=crop&w=800&q=80"
)
COFFEE_IMAGE_URL = (
    "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=800&q=80"
)
SOLD_IMAGE_URL = (
    "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=800&q=80"
)
STREAMING_IMAGE_URL = (
    "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=800&q=80"
)
GAMING_IMAGE_URL = (
    "https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?auto=format&fit=crop&w=800&q=80"
)
CINEMA_IMAGE_URL = (
    "https://images.unsplash.com/photo-1489185078527-9fce662d6c70?auto=format&fit=crop&w=800&q=80"
)
GROCERY_IMAGE_URL = (
    "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=800&q=80"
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

        available_coupons = [
            {
                "product_id": STREAMING_ID,
                "name": "Streaming Month Pass",
                "description": "One month of premium streaming",
                "image_url": STREAMING_IMAGE_URL,
                "cost_price": Decimal("9.00"),
                "margin_percentage": Decimal("20.0000"),
                "value": "DEMO-STREAM-30-DAYS",
            },
            {
                "product_id": GAMING_ID,
                "name": "Gaming Store $50 Credit",
                "description": "Digital credit for games and add-ons",
                "image_url": GAMING_IMAGE_URL,
                "cost_price": Decimal("42.00"),
                "margin_percentage": Decimal("15.0000"),
                "value": "DEMO-GAMING-50",
            },
            {
                "product_id": CINEMA_ID,
                "name": "Cinema Night Voucher",
                "description": "Two movie tickets and popcorn",
                "image_url": CINEMA_IMAGE_URL,
                "cost_price": Decimal("24.00"),
                "margin_percentage": Decimal("25.0000"),
                "value": "DEMO-CINEMA-NIGHT",
            },
            {
                "product_id": GROCERY_ID,
                "name": "Fresh Market $25 Coupon",
                "description": "Redeemable at participating fresh markets",
                "image_url": GROCERY_IMAGE_URL,
                "cost_price": Decimal("20.00"),
                "margin_percentage": Decimal("10.0000"),
                "value": "DEMO-FRESH-MARKET-25",
            },
        ]
        for coupon_data in available_coupons:
            product_id = coupon_data["product_id"]
            if session.get(Product, product_id) is None:
                _add_coupon(
                    session,
                    product_id=product_id,
                    name=coupon_data["name"],
                    description=coupon_data["description"],
                    image_url=coupon_data["image_url"],
                    cost_price=coupon_data["cost_price"],
                    margin_percentage=coupon_data["margin_percentage"],
                    value_type="STRING",
                    value=coupon_data["value"],
                )
            session.get(Product, product_id).image_url = coupon_data["image_url"]
            statuses.append((product_id, "available"))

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
