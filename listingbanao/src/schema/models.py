from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ProductStatus(str, Enum):
    GENERATED = "generated"
    EDITED = "edited"
    FAILED = "failed"


class ProductAttributes(BaseModel):
    color: str = ""
    fabric: str = ""
    occasion: str = ""
    work: str = ""
    length: str = ""
    pattern: str = ""
    sleeve_type: str = ""
    neckline: str = ""


class ProductListing(BaseModel):
    sku_id: str
    source_image: str
    image_issues: list[str] = Field(default_factory=list)

    title_en: str = ""
    title_hi: str = ""
    category: str = "Women > Ethnic Wear > Other"
    subcategory: str = "Other"
    attributes: ProductAttributes = Field(default_factory=ProductAttributes)

    bullets_en: list[str] = Field(default_factory=list)
    bullets_hi: list[str] = Field(default_factory=list)
    meta_description: str = ""

    confidence: float = 0.0
    status: ProductStatus = ProductStatus.GENERATED
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator("bullets_en", "bullets_hi", mode="before")
    @classmethod
    def trim_bullets(cls, value: list[str]) -> list[str]:
        if not value:
            return []
        return [b.strip() for b in value[:5] if b and b.strip()]

    @field_validator("confidence", mode="before")
    @classmethod
    def clamp_confidence(cls, value: float) -> float:
        try:
            return max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            return 0.0

    def mark_edited(self) -> None:
        self.status = ProductStatus.EDITED
        self.updated_at = datetime.now()


class SessionData(BaseModel):
    session_id: str
    vertical: str = "ethnic_wear"
    products: list[ProductListing] = Field(default_factory=list)
    settings: dict = Field(default_factory=lambda: {"language_mode": "hinglish"})
