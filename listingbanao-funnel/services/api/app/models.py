import secrets
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.plans import get_plan


def generate_license_key(plan_id: str) -> str:
    prefix = plan_id.upper()[:4].ljust(4, "X")
    chunk = secrets.token_hex(2).upper()
    return f"LB-{prefix}-{chunk}-{secrets.token_hex(2).upper()}-{secrets.token_hex(2).upper()}"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    razorpay_order_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    plan_id: Mapped[str] = mapped_column(String(32))
    amount_paise: Mapped[int] = mapped_column(Integer)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    payment_id: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class License(Base):
    __tablename__ = "licenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    license_key: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    plan_id: Mapped[str] = mapped_column(String(32))
    email: Mapped[str] = mapped_column(String(255))
    order_id: Mapped[int] = mapped_column(Integer)
    machine_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    listings_this_month: Mapped[int] = mapped_column(Integer, default=0)
    month_key: Mapped[str] = mapped_column(String(7), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def listing_cap(self) -> int | None:
        return get_plan(self.plan_id).monthly_listing_cap
