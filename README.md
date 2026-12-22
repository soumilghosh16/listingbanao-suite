# ListingBanao

ListingBanao turns **women’s ethnic-wear product photos** into marketplace-ready listings for **Amazon India** and **Meesho**.

A seller uploads saree, kurti, lehenga, salwar suit, or dupatta photos. The app checks image quality, uses Google Gemini to write **Hindi and English/Hinglish** titles, attributes, and bullet points, then lets the seller review the copy and download a CSV they can import into Seller Central or Meesho.

This repository also contains the sales funnel that sells that app: a marketing site, Razorpay checkout, license API, and a Windows desktop launcher that activates one PC and then opens ListingBanao.

## Exact use case

Indian marketplace sellers of women’s ethnic wear often photograph many SKUs and then type each listing by hand. ListingBanao is built for that job:

1. The seller buys a one-time license and activates it on one computer.
2. They paste their own Gemini API key. Listing generation runs locally; Google bills the Gemini usage.
3. They upload a ZIP or a batch of JPG/PNG/WebP photos (sample photos are in `listingbanao/sample_images/`).
4. ListingBanao flags blurry, low-resolution, or tiny files, then generates:
   - English/Hinglish title and Hindi title
   - Category and subcategory (Saree, Kurti, Dupatta, Lehenga, Salwar Suit, Other)
   - Color, fabric, occasion, and related attributes
   - English and Hindi bullet points
5. The seller edits any field, saves the session, and exports **Amazon India CSV** or **Meesho CSV**.

Supported vertical today: **women’s ethnic wear**. Other categories are not in this version.

## What is in this repo

| Folder | Role |
|--------|------|
| [`listingbanao/`](./listingbanao/) | Streamlit listing app: upload, Gemini generation, review, CSV export |
| [`listingbanao-funnel/marketing/site`](./listingbanao-funnel/marketing/site/) | Landing page, pricing, checkout |
| [`listingbanao-funnel/services/api`](./listingbanao-funnel/services/api/) | Orders, mock/Razorpay payment, license keys, activation |
| [`listingbanao-funnel/apps/desktop`](./listingbanao-funnel/apps/desktop/) | License window, then launches the Streamlit app |
| [`listingbanao-funnel/packages/license`](./listingbanao-funnel/packages/license/) | Machine ID and license API client |

Plans in the funnel: Starter ₹9,999 (500 listings/month), Shop ₹14,999, Pro ₹19,999. Each license activates on one PC.

## Prerequisites

- Windows 10/11 (the desktop launcher uses a Windows-style Tk window)
- Python 3.10 or newer
- Node.js 18 or newer (only if you run the marketing site)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
- Git

Clone the repo:

```powershell
git clone https://github.com/soumilghosh16/listingbanao-suite.git
cd listingbanao-suite
```

Use three terminals for a full local run: API, marketing site, then the desktop launcher.

## 1. Start the license API

The Streamlit app opens only after a license is activated, so the API must be running first.

```powershell
cd listingbanao-funnel\services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8080
```

Leave this terminal open. Check http://localhost:8080/health — it should return `{"status":"ok",...}`.

The example `.env` has `MOCK_PAYMENTS=true`, so local checkout does not call Razorpay. License emails print in this API terminal when `RESEND_API_KEY` is empty.

## 2. Start the marketing site (optional, used to get a local license)

```powershell
cd listingbanao-funnel\marketing\site
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

Open http://localhost:3000, enter an email, and click **Buy & download** on a plan. With mock payments the purchase completes immediately. Copy the **license key** from the API terminal output (`LB-...`).

## 3. Install and launch ListingBanao

The desktop launcher starts Streamlit with the same Python that runs the launcher, so install the listing-app packages in that environment too.

```powershell
cd listingbanao
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..\listingbanao-funnel\apps\desktop
..\..\..\listingbanao\.venv\Scripts\pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `listingbanao-funnel\apps\desktop\.env` and set `LISTINGBANAO_APP_DIR` to the real `listingbanao` folder on your machine:

```
LISTINGBANAO_API_URL=http://localhost:8080
LISTINGBANAO_APP_DIR=C:\path\to\listingbanao-suite\listingbanao
```

Keep the API running, then start the launcher from the desktop folder:

```powershell
cd listingbanao-funnel\apps\desktop
..\..\..\listingbanao\.venv\Scripts\python -m listingbanao_desktop
```

In the activation window, enter the same email used at checkout and the `LB-...` license key. After activation, Streamlit opens (usually http://localhost:8501).

On first launch the app asks for the Gemini API key, then lets you pick a model Google currently supports.

## 4. Generate listings

1. Upload 5 sample photos from `listingbanao\sample_images\`, or your own ZIP/images.
2. Click **Generate listings**.
3. Open each expander, fix titles or bullets if needed, and click **Save edits**.
4. Click **Export Amazon CSV** or **Export Meesho CSV** and download the file.
5. Open the CSV in Excel to confirm the columns before marketplace import.

Sessions are stored under `listingbanao\sessions\`. CSV files are written under `listingbanao\exports\`. Both folders stay on the local machine and are gitignored.

## Tests

Listing-app tests do not need a Gemini key:

```powershell
cd listingbanao
.\.venv\Scripts\Activate.ps1
python -m pytest tests/ -v
```

API tests:

```powershell
cd listingbanao-funnel\services\api
.\.venv\Scripts\Activate.ps1
pip install pytest httpx
pytest tests/ -v
```

## Secrets

Do not commit real keys. These files are gitignored:

- `listingbanao\.env`
- `listingbanao-funnel\services\api\.env`
- `listingbanao-funnel\apps\desktop\.env`
- `listingbanao-funnel\marketing\site\.env.local`

Copy the matching `*.example` files and fill in local values.

## More detail

- Listing app notes: [`listingbanao/README.md`](./listingbanao/README.md)
- Funnel, pricing, and deploy notes: [`listingbanao-funnel/README.md`](./listingbanao-funnel/README.md) and [`listingbanao-funnel/FUNNEL.md`](./listingbanao-funnel/FUNNEL.md)
