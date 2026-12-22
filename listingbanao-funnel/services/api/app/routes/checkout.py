from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

import razorpay

from app.config import settings
from app.db import get_db
from app.models import License, Order
from app.plans import get_plan
from app.services.email import send_fulfillment_email
from app.services.licensing import (
    create_activation_token,
    create_download_token,
    decode_download_token,
    issue_license_for_order,
    verify_razorpay_signature,
)

router = APIRouter(prefix="/api", tags=["checkout"])


class CreateOrderBody(BaseModel):
    plan: str
    email: EmailStr | None = None


class VerifyPaymentBody(BaseModel):
    plan: str
    email: EmailStr
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


@router.get("/plans")
def list_plans():
    from app.plans import PLANS

    return {
        pid: {
            "id": p.id,
            "name": p.name,
            "amount_paise": p.amount_paise,
            "amount_inr": p.amount_paise // 100,
            "monthly_listing_cap": p.monthly_listing_cap,
        }
        for pid, p in PLANS.items()
    }


@router.post("/create-order")
def create_order(body: CreateOrderBody, db: Session = Depends(get_db)):
    plan = get_plan(body.plan)
    receipt = f"{plan.id}_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

    if settings.mock_payments or not settings.razorpay_key_id:
        order_id = f"order_mock_{receipt}"
        amount = plan.amount_paise
    else:
        client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
        rp_order = client.order.create(
            {"amount": plan.amount_paise, "currency": "INR", "receipt": receipt}
        )
        order_id = rp_order["id"]
        amount = rp_order["amount"]

    row = Order(
        razorpay_order_id=order_id,
        plan_id=plan.id,
        amount_paise=amount,
        email=body.email.lower() if body.email else None,
        status="created",
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return {
        "order_id": order_id,
        "amount": amount,
        "currency": "INR",
        "key_id": settings.razorpay_key_id or "mock_key",
        "mock": settings.mock_payments or not settings.razorpay_key_id,
        "internal_order_id": row.id,
    }


@router.post("/verify-payment")
def verify_payment(body: VerifyPaymentBody, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.razorpay_order_id == body.razorpay_order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    if order.plan_id != body.plan:
        raise HTTPException(400, "Plan mismatch")

    if not verify_razorpay_signature(body.razorpay_order_id, body.razorpay_payment_id, body.razorpay_signature):
        raise HTTPException(400, "Invalid payment signature")

    if not order.payment_id:
        order.payment_id = body.razorpay_payment_id
        license_row = issue_license_for_order(db, order, body.email)
        token = create_download_token(order.id, order.plan_id, body.email)
        send_fulfillment_email(
            to_email=body.email,
            license_key=license_row.license_key,
            plan_name=get_plan(order.plan_id).name,
            download_token=token,
        )

    license_row = db.query(License).filter(License.order_id == order.id).first()
    return {
        "status": "paid",
        "license_key": license_row.license_key if license_row else None,
        "plan": order.plan_id,
    }


@router.get("/download")
def download_installer(token: str = Query(...)):
    try:
        payload = decode_download_token(token)
    except Exception as exc:
        raise HTTPException(400, "Invalid or expired download link") from exc
    return RedirectResponse(settings.installer_download_url)
