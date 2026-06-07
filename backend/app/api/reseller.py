import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.catalog import public_product_response
from app.core.errors import product_not_found
from app.core.security import require_reseller_token
from app.db.models import PurchaseChannel
from app.db.session import get_db
from app.repositories import products as product_repository
from app.schemas.public import (
    PublicProductResponse,
    PurchaseResponse,
    ResellerPurchaseRequest,
)
from app.services.purchases import purchase_product

router = APIRouter(
    prefix="/api/v1/products",
    tags=["reseller"],
    dependencies=[Depends(require_reseller_token)],
)


@router.get("", response_model=list[PublicProductResponse])
def list_products(db: Annotated[Session, Depends(get_db)]) -> list[PublicProductResponse]:
    return [public_product_response(*row) for row in product_repository.list_available_products(db)]


@router.get("/{product_id}", response_model=PublicProductResponse)
def get_product(
    product_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]
) -> PublicProductResponse:
    row = product_repository.get_available_product(db, product_id)
    if row is None:
        raise product_not_found()
    return public_product_response(*row)


@router.post("/{product_id}/purchase", response_model=PurchaseResponse)
def purchase(
    product_id: uuid.UUID,
    data: ResellerPurchaseRequest,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> PurchaseResponse:
    result = purchase_product(
        db,
        product_id,
        PurchaseChannel.RESELLER,
        reseller_price=data.reseller_price,
    )
    response.headers["Cache-Control"] = "no-store"
    return PurchaseResponse(**result.__dict__)
