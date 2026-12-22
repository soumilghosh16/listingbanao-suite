# ListingBanao

Bilingual (Hindi + English) product listing generator for Indian marketplace sellers.

Upload ethnic wear product photos → get titles, attributes, and bullet points → export Amazon India / Meesho CSV.

**Local-first.** No cloud hosting required for demos. Push to GitHub after you have tested locally.

## Features (v1)

- Batch upload (images or ZIP)
- Hindi + Hinglish listing generation via Gemini
- OpenCV image quality checks (blur, resolution)
- Editable review table
- Amazon India + Meesho CSV export
- Local session save/load

## Setup (Windows)

```powershell
cd C:\Users\LENOVO\Projects\listingbanao-suite\listingbanao
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set your Gemini API key:

```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.0-flash
```

Get a free key at: https://aistudio.google.com/apikey

## Run locally

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Open the URL shown in the terminal (usually http://localhost:8501).

## Tests (no API key needed)

```powershell
.\.venv\Scripts\python -m pytest tests/ -v
```

## Demo flow

1. Upload 5–10 saree/kurti photos (or a ZIP)
2. Click **Generate listings**
3. Review / edit titles in the expanders
4. Export Amazon or Meesho CSV
5. Open CSV in Excel to verify

## Project layout

```
listingbanao/
├── app.py                 # Streamlit UI
├── config/                # Settings + category taxonomy
├── prompts/               # Ethnic wear prompt templates
├── src/
│   ├── ingestion/        # ZIP / folder loading
│   ├── image_qc/          # OpenCV checks
│   ├── generator/         # Gemini listing pipeline
│   ├── export/            # Amazon + Meesho CSV
│   ├── schema/            # Pydantic models
│   └── session/           # Local JSON sessions
└── tests/
```

## Notes before GitHub

- `.env` is gitignored — never commit API keys
- `sessions/` and `exports/` are gitignored
- Git was not available on PATH when this project was created; install Git for Windows before `git init` / push

## Roadmap

- v1.1 Flipkart CSV + WhatsApp message templates
- v2.0 Electron desktop + license key
- Second vertical (mobile accessories)
