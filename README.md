# ListingBanao suite

Monorepo-style layout for the product and sales funnel.

| Folder | Purpose |
|--------|---------|
| [`listingbanao/`](./listingbanao/) | Streamlit app — listing generation (Hindi + English, CSV export) |
| [`listingbanao-funnel/`](./listingbanao-funnel/) | Marketing site, Razorpay API, license + desktop launcher |

## Paths (Windows)

```
C:\Users\LENOVO\Projects\listingbanao-suite\
├── listingbanao\
└── listingbanao-funnel\
```

See each subfolder's `README.md` for run instructions.

## After moving folders

If an old `Projects\listingbanao-funnel` stub remains (locked `.venv`), close terminals using it and delete that folder manually. Recreate the API venv if needed:

```powershell
cd listingbanao-funnel\services\api
Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```
