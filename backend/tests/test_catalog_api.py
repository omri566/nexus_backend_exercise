from app.core.config import get_settings
from tests.test_admin_api import ADMIN_HEADERS, coupon_payload

RESELLER_HEADERS = {"Authorization": f"Bearer {get_settings().reseller_api_token}"}


def test_reseller_catalog_requires_reseller_token(client):
    response = client.get("/api/v1/products")

    assert response.status_code == 401
    assert response.json()["error_code"] == "UNAUTHORIZED"


def test_admin_token_cannot_access_reseller_catalog(client):
    response = client.get("/api/v1/products", headers=ADMIN_HEADERS)

    assert response.status_code == 401


def test_catalog_exposes_only_public_fields(client):
    created = client.post(
        "/api/v1/admin/products", headers=ADMIN_HEADERS, json=coupon_payload()
    ).json()

    response = client.get("/api/v1/products", headers=RESELLER_HEADERS)

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": created["id"],
            "name": "Amazon Coupon",
            "description": "Gift card",
            "image_url": "https://example.com/amazon.png",
            "price": "100.00",
        }
    ]


def test_customer_catalog_is_public(client):
    client.post("/api/v1/admin/products", headers=ADMIN_HEADERS, json=coupon_payload())

    response = client.get("/api/v1/customer/products")

    assert response.status_code == 200
    assert len(response.json()) == 1
