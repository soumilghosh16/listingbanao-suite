from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import License
from app.plans import get_plan
from app.services.licensing import create_activation_token

router = APIRouter(prefix="/api/license", tags=["license"])


class ActivateBody(BaseModel):
    license_key: str
    email: EmailStr
    machine_hash: str


class UsageBody(BaseModel):
    license_key: str
    machine_hash: str
    count: int = 1


@router.post("/activate")
def activate(body: ActivateBody, db: Session = Depends(get_db)):
    row = (
        db.query(License)
        .filter(License.license_key == body.license_key.strip(), License.email == body.email.lower())
        .first()
    )
    if not row:
        raise HTTPException(404, "License not found")

    if row.machine_hash and row.machine_hash != body.machine_hash:
        raise HTTPException(403, "License already activated on another machine")

    row.machine_hash = body.machine_hash
    db.commit()

    token = create_activation_token(row.license_key, row.plan_id, body.machine_hash)
    plan = get_plan(row.plan_id)
    return {
        "activation_token": token,
        "plan_id": row.plan_id,
        "monthly_listing_cap": plan.monthly_listing_cap,
    }


@router.post("/usage")
def record_usage(body: UsageBody, db: Session = Depends(get_db)):
    row = db.query(License).filter(License.license_key == body.license_key.strip()).first()
    if not row or row.machine_hash != body.machine_hash:
        raise HTTPException(403, "Invalid license or machine")

    cap = row.listing_cap()
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    if row.month_key != month:
        row.month_key = month
        row.listings_this_month = 0

    if cap is not None and row.listings_this_month + body.count > cap:
        raise HTTPException(402, f"Monthly cap reached ({cap} listings)")

    row.listings_this_month += body.count
    db.commit()
    return {
        "listings_this_month": row.listings_this_month,
        "monthly_listing_cap": cap,
    }
