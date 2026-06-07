import uuid
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response
from sqlalchemy.orm import Session

from app.api.catalog import public_product_response
from app.db.models import PurchaseChannel
from app.db.session import get_db
from app.repositories import products as product_repository
from app.schemas.public import (
    CustomerPurchaseRequest,
    PublicProductResponse,
    PurchaseResponse,
)
from app.services.purchases import purchase_product

router = APIRouter(prefix="/api/v1/customer/products", tags=["customer"])


@router.get("", response_model=list[PublicProductResponse])
def list_products(db: Annotated[Session, Depends(get_db)]) -> list[PublicProductResponse]:
    return [public_product_response(*row) for row in product_repository.list_available_products(db)]


@router.post("/{product_id}/purchase", response_model=PurchaseResponse)
def purchase(
    product_id: uuid.UUID,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    _data: Annotated[CustomerPurchaseRequest | None, Body()] = None,
) -> PurchaseResponse:
    result = purchase_product(db, product_id, PurchaseChannel.CUSTOMER)
    response.headers["Cache-Control"] = "no-store"
    return PurchaseResponse(**result.__dict__)
