from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import Base, engine
from app.routes import checkout, license, webhooks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ListingBanao Funnel API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.app_base_url, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(checkout.router)
app.include_router(webhooks.router)
app.include_router(license.router)


@app.get("/health")
def health():
    return {"status": "ok", "mock_payments": settings.mock_payments}
