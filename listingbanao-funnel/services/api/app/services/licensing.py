import hashlib
import hmac
from datetime import datetime, timezone

import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.models import License, Order, generate_license_key
from app.plans import get_plan


def verify_razorpay_signature(order_id: str, payment_id: str, signature: str) -> bool:
    if settings.mock_payments:
        return True
    body = f"{order_id}|{payment_id}"
    expected = hmac.new(
        settings.razorpay_key_secret.encode(),
        body.encode(),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


def verify_webhook_signature(body: bytes, signature: str) -> bool:
    if not settings.razorpay_webhook_secret:
        return settings.mock_payments
    expected = hmac.new(
        settings.razorpay_webhook_secret.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


def issue_license_for_order(db: Session, order: Order, email: str) -> License:
    existing = db.query(License).filter(License.order_id == order.id).first()
    if existing:
        return existing

    plan = get_plan(order.plan_id)
    license_row = License(
        license_key=generate_license_key(order.plan_id),
        plan_id=plan.id,
        email=email.lower().strip(),
        order_id=order.id,
        month_key=datetime.now(timezone.utc).strftime("%Y-%m"),
    )
    db.add(license_row)
    order.status = "paid"
    order.email = email.lower().strip()
    db.commit()
    db.refresh(license_row)
    return license_row


def create_download_token(order_id: int, plan_id: str, email: str) -> str:
    payload = {
        "sub": "download",
        "order_id": order_id,
        "plan_id": plan_id,
        "email": email,
        "exp": datetime.now(timezone.utc).timestamp() + 72 * 3600,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_download_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])


def create_activation_token(license_key: str, plan_id: str, machine_hash: str) -> str:
    payload = {
        "sub": "activation",
        "license_key": license_key,
        "plan_id": plan_id,
        "machine_hash": machine_hash,
        "exp": datetime.now(timezone.utc).timestamp() + 30 * 86400,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
