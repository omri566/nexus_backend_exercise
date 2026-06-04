from app.db.models import Coupon, Product
from app.schemas.public import PublicProductResponse
from app.services.pricing import calculate_minimum_sell_price


def public_product_response(product: Product, coupon: Coupon) -> PublicProductResponse:
    return PublicProductResponse(
        id=product.id,
        name=product.name,
        description=product.description,
        image_url=product.image_url,
        price=calculate_minimum_sell_price(coupon.cost_price, coupon.margin_percentage),
    )
