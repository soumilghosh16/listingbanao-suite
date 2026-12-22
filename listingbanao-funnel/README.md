# ListingBanao Funnel

Sell → pay → license → download flow for [ListingBanao](../listingbanao).

Sellers buy a one-time license on the marketing site, receive a license key, activate one PC in the desktop launcher, and then use the listing app to turn ethnic-wear photos into Amazon India / Meesho CSVs.

| Piece | Path | Role |
|-------|------|------|
| Marketing site | `marketing/site` | Landing, pricing, Razorpay checkout |
| License API | `services/api` | Orders, webhooks, activation, download tokens |
| Desktop gate | `apps/desktop` | License check before running ListingBanao |
| Shared license client | `packages/license` | Machine ID + API calls |
| Docs | `docs` | Install + Amazon CSV import (Hindi/English) |

Step-by-step local run instructions for the whole suite are in the [root README](../README.md).

## Quick start (local dev)

### 1. API

```powershell
cd listingbanao-funnel\services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8080
```

`MOCK_PAYMENTS=true` in `.env.example` skips Razorpay and issues a license after checkout. The license key is printed in this terminal when `RESEND_API_KEY` is empty.

### 2. Marketing site

```powershell
cd listingbanao-funnel\marketing\site
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

Open http://localhost:3000

### 3. Desktop launcher

Install ListingBanao dependencies plus the desktop requirements in the listing-app virtualenv (the launcher starts Streamlit with that same Python). Set `LISTINGBANAO_APP_DIR` in `apps/desktop/.env` to the `listingbanao` folder, keep the API running, then:

```powershell
cd listingbanao-funnel\apps\desktop
..\..\..\listingbanao\.venv\Scripts\pip install -r requirements.txt
..\..\..\listingbanao\.venv\Scripts\python -m listingbanao_desktop
```

## Funnel flow

1. Customer buys on the marketing site → Razorpay Checkout (or mock payment in local dev)
2. `POST /api/verify-payment` + webhook `payment.captured`
3. API creates a license key → fulfillment email (console or Resend)
4. Customer downloads the installer via signed `/download?token=...`
5. Desktop app activates one machine → launches ListingBanao Streamlit

See [FUNNEL.md](./FUNNEL.md) for pricing tiers and the production checklist.

## Deploy (later)

- **Site:** Vercel → root `marketing/site`
- **API:** Railway / Render → `services/api`, set `DATABASE_URL` or use bundled SQLite volume
- **Releases:** GitHub Releases for `ListingBanao-Setup.exe` URL in `.env` `INSTALLER_DOWNLOAD_URL`
