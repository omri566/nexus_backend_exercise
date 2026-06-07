import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.errors import product_not_found
from app.core.security import require_admin_token
from app.db.models import Coupon, Product, Purchase
from app.db.session import get_db
from app.repositories import products as product_repository
from app.schemas.admin import AdminProductCreate, AdminProductPatch, AdminProductResponse
from app.services import products
from app.services.pricing import calculate_minimum_sell_price

router = APIRouter(
    prefix="/api/v1/admin/products",
    tags=["admin"],
    dependencies=[Depends(require_admin_token)],
)


def _response(product: Product, coupon: Coupon, purchase: Purchase | None) -> AdminProductResponse:
    return AdminProductResponse(
        id=product.id,
        type=product.type,
        name=product.name,
        description=product.description,
        image_url=product.image_url,
        cost_price=coupon.cost_price,
        margin_percentage=coupon.margin_percentage,
        minimum_sell_price=calculate_minimum_sell_price(
            coupon.cost_price, coupon.margin_percentage
        ),
        value_type=coupon.value_type,
        has_value=bool(coupon.value),
        sold_at=purchase.created_at if purchase else None,
        created_at=product.created_at,
        updated_at=product.updated_at,
    )


@router.get("", response_model=list[AdminProductResponse])
def list_products(db: Annotated[Session, Depends(get_db)]) -> list[AdminProductResponse]:
    return [_response(*row) for row in product_repository.list_admin_products(db)]


@router.get("/{product_id}", response_model=AdminProductResponse)
def get_product(
    product_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]
) -> AdminProductResponse:
    row = product_repository.get_admin_product(db, product_id)
    if row is None:
        raise product_not_found()
    return _response(*row)


@router.post("", response_model=AdminProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    data: AdminProductCreate, db: Annotated[Session, Depends(get_db)]
) -> AdminProductResponse:
    product, coupon = products.create_coupon(db, data)
    return _response(product, coupon, None)


@router.patch("/{product_id}", response_model=AdminProductResponse)
def update_product(
    product_id: uuid.UUID,
    data: AdminProductPatch,
    db: Annotated[Session, Depends(get_db)],
) -> AdminProductResponse:
    product, coupon, purchase = products.update_coupon(db, product_id, data)
    return _response(product, coupon, purchase)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]) -> Response:
    products.delete_coupon(db, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
