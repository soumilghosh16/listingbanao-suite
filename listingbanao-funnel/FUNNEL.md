# ListingBanao — concrete funnel

## Pricing (INR, one-time)

| Plan | Price | Rules |
|------|-------|--------|
| `starter` | ₹9,999 | 1 PC, 500 listings/month |
| `pro` | ₹19,999 | 1 PC, unlimited |
| `shop` | ₹14,999 | 1 PC, unlimited + WhatsApp export (in ListingBanao app) |

## Pages

- `/` — hero, pricing, FAQ, buy  
- `/thanks` — post-payment, check email  
- `/docs/install` — static (in `docs/`)  
- API `/download?token=` — signed JWT, 72h expiry  

## Webhook events

- `payment.captured` → idempotent license issue + email  

## Analytics goals (manual / Plausible later)

`view_pricing` → `begin_checkout` → `purchase` → `activate_success` → `export_csv`
