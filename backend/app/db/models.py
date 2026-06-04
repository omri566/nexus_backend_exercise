import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    desc,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class ProductType(str, enum.Enum):
    COUPON = "COUPON"


class CouponValueType(str, enum.Enum):
    STRING = "STRING"
    IMAGE = "IMAGE"


class PurchaseChannel(str, enum.Enum):
    CUSTOMER = "CUSTOMER"
    RESELLER = "RESELLER"


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="ck_products_name_not_blank"),
        CheckConstraint("btrim(image_url) <> ''", name="ck_products_image_url_not_blank"),
        CheckConstraint("type IN ('COUPON')", name="ck_products_type"),
        Index("ix_products_created_at_id", desc("created_at"), "id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    coupon: Mapped["Coupon"] = relationship(
        back_populates="product", cascade="all, delete-orphan", passive_deletes=True
    )
    purchase: Mapped["Purchase | None"] = relationship(back_populates="product", uselist=False)


class Coupon(Base):
    __tablename__ = "coupons"
    __table_args__ = (
        CheckConstraint("cost_price >= 0", name="ck_coupons_cost_price_nonnegative"),
        CheckConstraint("margin_percentage >= 0", name="ck_coupons_margin_percentage_nonnegative"),
        CheckConstraint("btrim(value) <> ''", name="ck_coupons_value_not_blank"),
        CheckConstraint("value_type IN ('STRING', 'IMAGE')", name="ck_coupons_value_type"),
        UniqueConstraint("value_type", "value", name="uq_coupons_value_type_value"),
    )

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), primary_key=True
    )
    cost_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    margin_percentage: Mapped[Decimal] = mapped_column(Numeric(7, 4), nullable=False)
    value_type: Mapped[str] = mapped_column(String(32), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)

    product: Mapped[Product] = relationship(back_populates="coupon")


class Purchase(Base):
    __tablename__ = "purchases"
    __table_args__ = (
        CheckConstraint(
            "minimum_sell_price_at_purchase >= 0",
            name="ck_purchases_minimum_price_nonnegative",
        ),
        CheckConstraint(
            "final_price >= minimum_sell_price_at_purchase",
            name="ck_purchases_final_price_meets_minimum",
        ),
        CheckConstraint("channel IN ('CUSTOMER', 'RESELLER')", name="ck_purchases_channel"),
        UniqueConstraint("product_id", name="uq_purchases_product_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="RESTRICT"), nullable=False
    )
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    minimum_sell_price_at_purchase: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    final_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    product: Mapped[Product] = relationship(back_populates="purchase")
