# ListingBanao

Bilingual listing generator for Indian marketplace sellers of **women’s ethnic wear**.

Upload saree, kurti, lehenga, salwar suit, or dupatta photos. ListingBanao checks image quality, writes Hindi and English/Hinglish titles, attributes, and bullets with Gemini, then exports Amazon India or Meesho CSV.

The Streamlit screen opens only after a license is activated. Full setup, including the license API and desktop launcher, is in the [suite README](../README.md).

## Features

- Batch upload (images or ZIP)
- Hindi + Hinglish listing generation via the seller’s Gemini key
- OpenCV image quality checks (blur, resolution, file size)
- Editable review table
- Amazon India + Meesho CSV export
- Local session save/load

## Setup (Windows)

```powershell
cd listingbanao
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..\listingbanao-funnel\apps\desktop
..\..\..\listingbanao\.venv\Scripts\pip install -r requirements.txt
Copy-Item .env.example .env
```

Start the license API first (`listingbanao-funnel/services/api` on port 8080). Set `LISTINGBANAO_APP_DIR` in `listingbanao-funnel/apps/desktop/.env` to this folder, then:

```powershell
cd listingbanao-funnel\apps\desktop
..\..\..\listingbanao\.venv\Scripts\python -m listingbanao_desktop
```

Activate with the purchase email and license key. The app then asks for a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

## Demo flow

1. Upload photos from `sample_images/` (or a ZIP of your own SKUs)
2. Click **Generate listings**
3. Review / edit titles in the expanders
4. Export Amazon or Meesho CSV
5. Open the CSV in Excel to verify

## Tests (no API key needed)

```powershell
.\.venv\Scripts\python -m pytest tests/ -v
```

## Project layout

```
listingbanao/
├── app.py                 # Streamlit UI
├── config/                # Settings + category taxonomy
├── prompts/               # Ethnic wear prompt templates
├── sample_images/         # Demo photos
├── src/
│   ├── ingestion/         # ZIP / folder loading
│   ├── image_qc/          # OpenCV checks
│   ├── generator/         # Gemini listing pipeline
│   ├── export/            # Amazon + Meesho CSV
│   ├── schema/            # Pydantic models
│   └── session/           # Local JSON sessions
└── tests/
```

## Local data

- License and Gemini key are stored on the PC under the ListingBanao app-data folder
- `sessions/` and `exports/` are gitignored
