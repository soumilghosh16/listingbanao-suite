import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import License, Order
from app.plans import get_plan
from app.services.email import send_fulfillment_email
from app.services.licensing import (
    create_download_token,
    issue_license_for_order,
    verify_webhook_signature,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("/razorpay")
async def razorpay_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    if not verify_webhook_signature(body, signature):
        raise HTTPException(400, "Invalid webhook signature")

    payload = json.loads(body)
    event = payload.get("event")
    if event != "payment.captured":
        return {"ok": True, "ignored": event}

    payment = payload["payload"]["payment"]["entity"]
    order_id = payment.get("order_id")
    payment_id = payment.get("id")
    email = payment.get("email") or payment.get("notes", {}).get("email")

    order = db.query(Order).filter(Order.razorpay_order_id == order_id).first()
    if not order:
        logger.warning("Webhook order not found: %s", order_id)
        return {"ok": True}

    if order.payment_id == payment_id:
        return {"ok": True, "duplicate": True}

    if not email:
        logger.warning("Webhook missing email for order %s", order_id)
        return {"ok": True, "missing_email": True}

    order.payment_id = payment_id
    license_row = issue_license_for_order(db, order, email)
    token = create_download_token(order.id, order.plan_id, email)
    send_fulfillment_email(
        to_email=email,
        license_key=license_row.license_key,
        plan_name=get_plan(order.plan_id).name,
        download_token=token,
    )
    return {"ok": True}
