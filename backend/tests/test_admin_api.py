import uuid
from decimal import Decimal

from sqlalchemy import select

from app.core.config import get_settings
from app.db.models import Coupon

ADMIN_HEADERS = {"Authorization": f"Bearer {get_settings().admin_api_token}"}


def coupon_payload(**overrides):
    payload = {
        "type": "COUPON",
        "name": "Amazon Coupon",
        "description": "Gift card",
        "image_url": "https://example.com/amazon.png",
        "cost_price": 80.00,
        "margin_percentage": 25.00,
        "value_type": "STRING",
        "value": "AMAZON-SECRET",
    }
    payload.update(overrides)
    return payload


def test_admin_requires_admin_token(client):
    response = client.get("/api/v1/admin/products")

    assert response.status_code == 401
    assert response.json()["error_code"] == "UNAUTHORIZED"


def test_admin_create_calculates_price_and_never_returns_coupon_value(client, db_session):
    response = client.post("/api/v1/admin/products", headers=ADMIN_HEADERS, json=coupon_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["minimum_sell_price"] == 100.0
    assert body["has_value"] is True
    assert "value" not in body

    coupon = db_session.scalar(select(Coupon))
    assert coupon is not None
    assert coupon.value == "AMAZON-SECRET"
    assert coupon.cost_price == Decimal("80.00")


def test_admin_create_preserves_margin_percentage_precision(client):
    response = client.post(
        "/api/v1/admin/products",
        headers=ADMIN_HEADERS,
        json=coupon_payload(margin_percentage=12.3456),
    )

    assert response.status_code == 201
    assert response.json()["margin_percentage"] == 12.3456
    assert response.json()["minimum_sell_price"] == 89.88


def test_admin_rejects_client_supplied_minimum_price(client):
    response = client.post(
        "/api/v1/admin/products",
        headers=ADMIN_HEADERS,
        json=coupon_payload(minimum_sell_price=1),
    )

    assert response.status_code == 400
    assert response.json()["error_code"] == "VALIDATION_ERROR"


def test_admin_create_returns_validation_error_when_calculated_price_overflows(client):
    response = client.post(
        "/api/v1/admin/products",
        headers=ADMIN_HEADERS,
        json=coupon_payload(
            cost_price=9_999_999_999.99,
            margin_percentage=1,
            value="OVERFLOW-CREATE-SECRET",
        ),
    )

    assert response.status_code == 400
    assert response.json()["error_code"] == "VALIDATION_ERROR"


def test_admin_detail_never_returns_coupon_value(client):
    created = client.post(
        "/api/v1/admin/products", headers=ADMIN_HEADERS, json=coupon_payload()
    ).json()

    response = client.get(f"/api/v1/admin/products/{created['id']}", headers=ADMIN_HEADERS)

    assert response.status_code == 200
    assert "value" not in response.json()


def test_admin_returns_not_found_for_unknown_product(client):
    response = client.get(f"/api/v1/admin/products/{uuid.uuid4()}", headers=ADMIN_HEADERS)

    assert response.status_code == 404
    assert response.json()["error_code"] == "PRODUCT_NOT_FOUND"


def test_admin_rejects_duplicate_coupon_value(client):
    first = client.post("/api/v1/admin/products", headers=ADMIN_HEADERS, json=coupon_payload())
    second = client.post(
        "/api/v1/admin/products",
        headers=ADMIN_HEADERS,
        json=coupon_payload(name="Another coupon"),
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error_code"] == "COUPON_VALUE_ALREADY_EXISTS"
