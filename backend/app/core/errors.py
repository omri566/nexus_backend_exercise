import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class DomainError(Exception):
    def __init__(self, status_code: int, error_code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.message = message


def product_not_found() -> DomainError:
    return DomainError(404, "PRODUCT_NOT_FOUND", "Product not found")


def product_already_sold(message: str = "Product is already sold") -> DomainError:
    return DomainError(409, "PRODUCT_ALREADY_SOLD", message)


def validation_error(message: str = "Invalid request body") -> DomainError:
    return DomainError(400, "VALIDATION_ERROR", message)


def coupon_value_already_exists() -> DomainError:
    return DomainError(409, "COUPON_VALUE_ALREADY_EXISTS", "Coupon value already exists")


def reseller_price_too_low() -> DomainError:
    return DomainError(
        400,
        "RESELLER_PRICE_TOO_LOW",
        "Reseller price must be greater than or equal to the minimum sell price",
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def handle_domain_error(_request: Request, error: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=error.status_code,
            content={"error_code": error.error_code, "message": error.message},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation(
        _request: Request, _error: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error_code": "VALIDATION_ERROR", "message": "Invalid request body"},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, error: Exception) -> JSONResponse:
        logger.exception("Unexpected application error", exc_info=error)
        return JSONResponse(
            status_code=500,
            content={"error_code": "INTERNAL_ERROR", "message": "Internal server error"},
        )
