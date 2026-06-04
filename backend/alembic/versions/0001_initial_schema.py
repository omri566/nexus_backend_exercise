"""Create coupon marketplace schema.

Revision ID: 0001
Revises:
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "products",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("type", sa.String(length=32), nullable=False),
        sa.Column("image_url", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("btrim(name) <> ''", name="ck_products_name_not_blank"),
        sa.CheckConstraint("btrim(image_url) <> ''", name="ck_products_image_url_not_blank"),
        sa.CheckConstraint("type IN ('COUPON')", name="ck_products_type"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_products_created_at_id",
        "products",
        [sa.text("created_at DESC"), "id"],
        unique=False,
    )

    op.create_table(
        "coupons",
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cost_price", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("margin_percentage", sa.Numeric(precision=7, scale=4), nullable=False),
        sa.Column("value_type", sa.String(length=32), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.CheckConstraint("cost_price >= 0", name="ck_coupons_cost_price_nonnegative"),
        sa.CheckConstraint(
            "margin_percentage >= 0",
            name="ck_coupons_margin_percentage_nonnegative",
        ),
        sa.CheckConstraint("btrim(value) <> ''", name="ck_coupons_value_not_blank"),
        sa.CheckConstraint("value_type IN ('STRING', 'IMAGE')", name="ck_coupons_value_type"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("product_id"),
        sa.UniqueConstraint("value_type", "value", name="uq_coupons_value_type_value"),
    )

    op.create_table(
        "purchases",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("channel", sa.String(length=32), nullable=False),
        sa.Column(
            "minimum_sell_price_at_purchase",
            sa.Numeric(precision=12, scale=2),
            nullable=False,
        ),
        sa.Column("final_price", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "minimum_sell_price_at_purchase >= 0",
            name="ck_purchases_minimum_price_nonnegative",
        ),
        sa.CheckConstraint(
            "final_price >= minimum_sell_price_at_purchase",
            name="ck_purchases_final_price_meets_minimum",
        ),
        sa.CheckConstraint(
            "channel IN ('CUSTOMER', 'RESELLER')",
            name="ck_purchases_channel",
        ),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("product_id", name="uq_purchases_product_id"),
    )


def downgrade() -> None:
    op.drop_table("purchases")
    op.drop_table("coupons")
    op.drop_index("ix_products_created_at_id", table_name="products")
    op.drop_table("products")
