from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import func, select

from app.db.models import Purchase
from tests.test_admin_api import ADMIN_HEADERS, coupon_payload
from tests.test_catalog_api import RESELLER_HEADERS


def create_coupon(client, **overrides):
    response = client.post(
        "/api/v1/admin/products",
        headers=ADMIN_HEADERS,
        json=coupon_payload(**overrides),
    )
    assert response.status_code == 201
    return response.json()


def test_reseller_purchase_rejects_price_below_minimum_without_revealing_value(client):
    product = create_coupon(client)

    response = client.post(
        f"/api/v1/products/{product['id']}/purchase",
        headers=RESELLER_HEADERS,
        json={"reseller_price": 99.99},
    )

    assert response.status_code == 400
    assert response.json()["error_code"] == "RESELLER_PRICE_TOO_LOW"
    assert "value" not in response.json()


def test_reseller_purchase_returns_coupon_value_and_no_store_header(client):
    product = create_coupon(client)

    response = client.post(
        f"/api/v1/products/{product['id']}/purchase",
        headers=RESELLER_HEADERS,
        json={"reseller_price": 120.00},
    )

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {
        "product_id": product["id"],
        "final_price": "120.0",
        "value_type": "STRING",
        "value": "AMAZON-SECRET",
    }


def test_reseller_purchase_succeeds_at_exact_minimum_price(client):
    product = create_coupon(client)

    response = client.post(
        f"/api/v1/products/{product['id']}/purchase",
        headers=RESELLER_HEADERS,
        json={"reseller_price": 100.00},
    )

    assert response.status_code == 200
    assert response.json()["final_price"] == "100.0"


def test_customer_purchase_uses_minimum_price_and_rejects_override(client):
    product = create_coupon(client)

    invalid = client.post(
        f"/api/v1/customer/products/{product['id']}/purchase",
        json={"reseller_price": 1},
    )
    success = client.post(f"/api/v1/customer/products/{product['id']}/purchase")

    assert invalid.status_code == 400
    assert success.status_code == 200
    assert success.json()["final_price"] == "100.00"


def test_sold_product_disappears_from_catalog_and_second_purchase_conflicts(client):
    product = create_coupon(client)
    first = client.post(f"/api/v1/customer/products/{product['id']}/purchase")

    detail = client.get(f"/api/v1/products/{product['id']}", headers=RESELLER_HEADERS)
    second = client.post(f"/api/v1/customer/products/{product['id']}/purchase")

    assert first.status_code == 200
    assert detail.status_code == 404
    assert detail.json()["error_code"] == "PRODUCT_NOT_FOUND"
    assert second.status_code == 409
    assert second.json()["error_code"] == "PRODUCT_ALREADY_SOLD"


def test_concurrent_purchase_creates_exactly_one_purchase(client, db_session):
    product = create_coupon(client)
    path = f"/api/v1/customer/products/{product['id']}/purchase"

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(lambda _index: client.post(path), range(2)))

    assert sorted(response.status_code for response in responses) == [200, 409]
    assert db_session.scalar(select(func.count()).select_from(Purchase)) == 1


def test_customer_and_reseller_race_has_exactly_one_winner(client, db_session):
    product = create_coupon(client)
    customer_path = f"/api/v1/customer/products/{product['id']}/purchase"
    reseller_path = f"/api/v1/products/{product['id']}/purchase"

    with ThreadPoolExecutor(max_workers=2) as executor:
        customer_future = executor.submit(client.post, customer_path)
        reseller_future = executor.submit(
            client.post,
            reseller_path,
            headers=RESELLER_HEADERS,
            json={"reseller_price": 120.00},
        )
        responses = [customer_future.result(), reseller_future.result()]

    assert sorted(response.status_code for response in responses) == [200, 409]
    assert db_session.scalar(select(func.count()).select_from(Purchase)) == 1


def test_purchase_and_delete_race_preserves_valid_state(client):
    product = create_coupon(client)
    purchase_path = f"/api/v1/customer/products/{product['id']}/purchase"
    admin_path = f"/api/v1/admin/products/{product['id']}"

    with ThreadPoolExecutor(max_workers=2) as executor:
        purchase_future = executor.submit(client.post, purchase_path)
        delete_future = executor.submit(client.delete, admin_path, headers=ADMIN_HEADERS)
        purchase_response = purchase_future.result()
        delete_response = delete_future.result()

    assert sorted([purchase_response.status_code, delete_response.status_code]) in (
        [200, 409],
        [204, 404],
    )


def test_purchase_and_protected_patch_race_preserves_valid_state(client):
    product = create_coupon(client)
    purchase_path = f"/api/v1/customer/products/{product['id']}/purchase"
    admin_path = f"/api/v1/admin/products/{product['id']}"

    with ThreadPoolExecutor(max_workers=2) as executor:
        purchase_future = executor.submit(client.post, purchase_path)
        patch_future = executor.submit(
            client.patch,
            admin_path,
            headers=ADMIN_HEADERS,
            json={"cost_price": 90.00},
        )
        purchase_response = purchase_future.result()
        patch_response = patch_future.result()

    assert purchase_response.status_code == 200
    assert patch_response.status_code in (200, 409)
