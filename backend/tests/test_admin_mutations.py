from tests.test_admin_api import ADMIN_HEADERS, coupon_payload


def create_coupon(client):
    response = client.post("/api/v1/admin/products", headers=ADMIN_HEADERS, json=coupon_payload())
    assert response.status_code == 201
    return response.json()


def test_admin_can_update_unsold_coupon_without_returning_secret(client):
    product = create_coupon(client)

    response = client.patch(
        f"/api/v1/admin/products/{product['id']}",
        headers=ADMIN_HEADERS,
        json={"cost_price": 90.0, "value": "REPLACEMENT-SECRET"},
    )

    assert response.status_code == 200
    assert response.json()["minimum_sell_price"] == "112.50"
    assert "value" not in response.json()


def test_admin_patch_ignores_explicit_null_fields(client):
    product = create_coupon(client)

    response = client.patch(
        f"/api/v1/admin/products/{product['id']}",
        headers=ADMIN_HEADERS,
        json={"value_type": None, "value": None, "cost_price": None},
    )

    assert response.status_code == 200
    assert response.json()["value_type"] == "STRING"
    assert response.json()["cost_price"] == "80.00"


def test_admin_patch_returns_validation_error_when_calculated_price_overflows(client):
    product = create_coupon(client)

    response = client.patch(
        f"/api/v1/admin/products/{product['id']}",
        headers=ADMIN_HEADERS,
        json={"cost_price": 9_999_999_999.99},
    )

    assert response.status_code == 400
    assert response.json()["error_code"] == "VALIDATION_ERROR"


def test_admin_cannot_change_or_delete_sold_coupon(client):
    product = create_coupon(client)
    purchased = client.post(f"/api/v1/customer/products/{product['id']}/purchase")
    assert purchased.status_code == 200

    patch = client.patch(
        f"/api/v1/admin/products/{product['id']}",
        headers=ADMIN_HEADERS,
        json={"cost_price": 90.0},
    )
    delete = client.delete(f"/api/v1/admin/products/{product['id']}", headers=ADMIN_HEADERS)

    assert patch.status_code == 409
    assert patch.json()["error_code"] == "PRODUCT_ALREADY_SOLD"
    assert delete.status_code == 409
    assert delete.json()["error_code"] == "PRODUCT_ALREADY_SOLD"


def test_admin_can_delete_unsold_coupon(client):
    product = create_coupon(client)

    response = client.delete(f"/api/v1/admin/products/{product['id']}", headers=ADMIN_HEADERS)

    assert response.status_code == 204
    missing = client.get(f"/api/v1/admin/products/{product['id']}", headers=ADMIN_HEADERS)
    assert missing.status_code == 404


def test_admin_can_change_metadata_after_sale(client):
    product = create_coupon(client)
    client.post(f"/api/v1/customer/products/{product['id']}/purchase")

    response = client.patch(
        f"/api/v1/admin/products/{product['id']}",
        headers=ADMIN_HEADERS,
        json={"name": "Updated sold coupon"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated sold coupon"
    assert response.json()["sold_at"] is not None
