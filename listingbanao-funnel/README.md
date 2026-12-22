# ListingBanao Funnel

Automated **sell → pay → license → download** funnel for [ListingBanao](../listingbanao) (sibling folder under `listingbanao-suite/`).

| Piece | Path | Role |
|-------|------|------|
| Marketing site | `marketing/site` | Landing, pricing, Razorpay checkout |
| License API | `services/api` | Orders, webhooks, activation, download tokens |
| Desktop gate | `apps/desktop` | License check before running ListingBanao |
| Shared license client | `packages/license` | Machine ID + API calls |
| Docs | `docs` | Install + Amazon CSV import (Hindi/English) |

## Quick start (local dev)

### 1. API

```powershell
cd C:\Users\LENOVO\Projects\listingbanao-suite\listingbanao-funnel\services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Fill Razorpay test keys + JWT secret
uvicorn app.main:app --reload --port 8080
```

### 2. Marketing site

```powershell
cd C:\Users\LENOVO\Projects\listingbanao-suite\listingbanao-funnel\marketing\site
npm install
Copy-Item .env.local.example .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8080
# NEXT_PUBLIC_RAZORPAY_KEY_ID=rzp_test_...
npm run dev
```

Open http://localhost:3000

### 3. Desktop (license gate → ListingBanao)

```powershell
cd C:\Users\LENOVO\Projects\listingbanao-suite\listingbanao-funnel\apps\desktop
pip install -e ..\..\packages\license
pip install -r requirements.txt
python -m listingbanao_desktop
```

Set `LISTINGBANAO_APP_DIR=C:\Users\LENOVO\Projects\listingbanao-suite\listingbanao` in `.env`.

## Funnel flow

1. Customer buys on marketing site → Razorpay Checkout  
2. `POST /api/verify-payment` + webhook `payment.captured`  
3. API creates license key → fulfillment email (console or Resend)  
4. Customer downloads installer via signed `/download?token=...`  
5. Desktop app activates one machine → launches ListingBanao Streamlit  

See [FUNNEL.md](./FUNNEL.md) for pricing tiers and production checklist.

## Deploy (later)

- **Site:** Vercel → root `marketing/site`  
- **API:** Railway / Render → `services/api`, set `DATABASE_URL` or use bundled SQLite volume  
- **Releases:** GitHub Releases for `ListingBanao-Setup.exe` URL in `.env` `INSTALLER_DOWNLOAD_URL`

## Related project

Product UI and listing pipeline live in **`../listingbanao`** — this repo only handles monetization and delivery.
