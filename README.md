# Digital Coupon Marketplace

A backend-focused marketplace for one-time digital coupons sold directly to customers or through
authenticated resellers.

## Stack

- FastAPI, SQLAlchemy 2, Alembic, PostgreSQL
- React and Vite
- Docker Compose
- pytest, pytest-cov, ruff, GitHub Actions

## Run

```bash
cp .env.example .env
docker compose up --build
docker compose exec backend python -m app.scripts.seed
```

- Frontend: http://localhost:3000
- OpenAPI: http://localhost:8000/docs
- Health: http://localhost:8000/health

The demo tokens in `.env.example` are:

```text
Admin: dev-admin-token
Reseller: dev-reseller-token
```

The seed command is idempotent and prints deterministic product IDs and statuses only. It never
prints coupon secrets.

## Verify

Tests use `coupon_marketplace_test`, a database isolated from the development data used by the
frontend. The test suite refuses to run if the test and development URLs match or the test URL does
not contain `test`.

```bash
docker compose exec backend pytest --cov=app
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
docker compose build frontend
```

## Reseller API

All reseller endpoints require:

```text
Authorization: Bearer dev-reseller-token
```

List available products:

```bash
curl -H "Authorization: Bearer dev-reseller-token" \
  http://localhost:8000/api/v1/products
```

Get an available product:

```bash
curl -H "Authorization: Bearer dev-reseller-token" \
  http://localhost:8000/api/v1/products/10000000-0000-0000-0000-000000000001
```

Purchase at or above the minimum price:

```bash
curl -X POST \
  -H "Authorization: Bearer dev-reseller-token" \
  -H "Content-Type: application/json" \
  -d '{"reseller_price": 120.00}' \
  http://localhost:8000/api/v1/products/10000000-0000-0000-0000-000000000001/purchase
```

The successful purchase response is the only API response that returns the coupon value.

## Design Notes

- `products` contains shared catalog fields and `coupons` contains coupon-specific fields. The
  current API and service layer intentionally support only coupon products; adding another product
  type would require a new subtype schema, repository/service flow, and migration.
- A unique `purchases.product_id` row is the definitive sold state.
- Available-product queries use an indexed anti-join against purchases.
- Minimum price is calculated dynamically using `Decimal` and always rounded up to the nearest cent.
- `minimum_sell_price_at_purchase` and `final_price` preserve the sale audit record.
- Purchase, protected admin update, and delete operations lock the same product row.
- Coupon values are write-only through admin APIs and are never logged.
- Successful purchase responses use `Cache-Control: no-store`.
- Direct customer purchases require explicit confirmation of the product and final price.
- Admin and reseller bearer tokens are distinct, validated at startup, and compared in constant time.

## Error Format

```json
{
  "error_code": "PRODUCT_ALREADY_SOLD",
  "message": "Product is already sold"
}
```

## Intentional Scope

The exercise keeps customer purchase anonymous and uses environment-configured admin/reseller
tokens. Production extensions would include customer payment authorization, multiple reseller
accounts and token rotation, idempotency keys, pagination, rate limiting, coupon-secret encryption,
object storage for uploaded images, and additional product-type implementations.
