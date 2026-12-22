from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    id: str
    name: str
    amount_paise: int
    monthly_listing_cap: int | None  # None = unlimited


PLANS: dict[str, Plan] = {
    "starter": Plan("starter", "Starter", 999_900, 500),
    "pro": Plan("pro", "Pro", 1_999_900, None),
    "shop": Plan("shop", "Shop", 1_499_900, None),
}


def get_plan(plan_id: str) -> Plan:
    if plan_id not in PLANS:
        raise ValueError(f"Unknown plan: {plan_id}")
    return PLANS[plan_id]
