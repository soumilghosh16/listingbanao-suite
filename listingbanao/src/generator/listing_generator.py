import json
import re
from pathlib import Path

from google import genai
from google.genai import types
import yaml
from PIL import Image

from config.settings import CONFIG_DIR, GEMINI_MODEL, MAX_IMAGE_DIMENSION, PROMPTS_DIR
from src.schema.models import ProductAttributes, ProductListing, ProductStatus
from src.seller_setup import load_gemini_key, load_selected_model

def _load_categories() -> dict:
    with open(CONFIG_DIR / "categories.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _load_prompts() -> dict:
    with open(PROMPTS_DIR / "ethnic_wear.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _prepare_image(image_path: Path) -> Image.Image:
    img = Image.open(image_path)
    if img.mode != "RGB":
        img = img.convert("RGB")
    w, h = img.size
    if max(w, h) > MAX_IMAGE_DIMENSION:
        scale = MAX_IMAGE_DIMENSION / max(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    return img


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


class GeminiClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        key = (api_key or load_gemini_key()).strip()
        if not key:
            raise ValueError("Gemini API key not set. Enter it in the app after license activation.")
        self.client = genai.Client(api_key=key)
        self.model = (model or load_selected_model() or GEMINI_MODEL).strip()

    def generate_listing(self, image_path: Path, sku_id: str) -> dict:
        categories = _load_categories()
        prompts = _load_prompts()
        category_list = "\n".join(f"- {c}" for c in categories["categories"])

        system = prompts["system"]
        user = (
            prompts["user"]
            .replace("{categories}", category_list)
            .replace("{sku_id}", sku_id)
        )
        image = _prepare_image(image_path)

        response = self.client.models.generate_content(
            model=self.model,
            contents=[system, user, image],
            config=types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=1500,
                response_mime_type="application/json",
            ),
        )
        return _extract_json(response.text)


def _default_category(subcategory: str, categories: dict) -> str:
    mapping = {
        "Saree": "Women > Ethnic Wear > Sarees",
        "Kurti": "Women > Ethnic Wear > Kurtis & Kurtas",
        "Dupatta": "Women > Ethnic Wear > Dupattas & Shawls",
        "Lehenga": "Women > Ethnic Wear > Lehengas",
        "Salwar Suit": "Women > Ethnic Wear > Salwar Suits",
    }
    return mapping.get(subcategory, "Women > Ethnic Wear > Other")


def _validate_and_build(data: dict, sku_id: str, source_image: str, image_issues: list[str]) -> ProductListing:
    categories = _load_categories()
    allowed = set(categories["categories"])
    allowed_subcats = set(categories["subcategories"])

    subcategory = data.get("subcategory", "Other")
    if subcategory not in allowed_subcats:
        subcategory = "Other"

    category = data.get("category", "")
    category_defaulted = False
    if category not in allowed:
        category = _default_category(subcategory, categories)
        category_defaulted = True

    attrs_raw = data.get("attributes") or {}
    attributes = ProductAttributes(
        color=str(attrs_raw.get("color", "")),
        fabric=str(attrs_raw.get("fabric", "")),
        occasion=str(attrs_raw.get("occasion", "")),
        work=str(attrs_raw.get("work", "")),
        length=str(attrs_raw.get("length", "")),
        pattern=str(attrs_raw.get("pattern", "")),
        sleeve_type=str(attrs_raw.get("sleeve_type", "")),
        neckline=str(attrs_raw.get("neckline", "")),
    )

    confidence = float(data.get("confidence", 0.8))
    if category_defaulted:
        confidence -= 0.1

    from src.image_qc.checker import adjust_confidence_for_issues

    confidence = adjust_confidence_for_issues(confidence, image_issues)

    return ProductListing(
        sku_id=sku_id,
        source_image=source_image,
        image_issues=image_issues,
        title_en=str(data.get("title_en", ""))[:200],
        title_hi=str(data.get("title_hi", ""))[:200],
        category=category,
        subcategory=subcategory,
        attributes=attributes,
        bullets_en=data.get("bullets_en") or [],
        bullets_hi=data.get("bullets_hi") or [],
        meta_description=str(data.get("meta_description", ""))[:300],
        confidence=confidence,
        status=ProductStatus.GENERATED,
    )


def generate_listing_for_image(
    client: GeminiClient,
    sku_id: str,
    image_path: Path,
    image_issues: list[str],
) -> ProductListing:
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            data = client.generate_listing(image_path, sku_id)
            return _validate_and_build(data, sku_id, str(image_path), image_issues)
        except (json.JSONDecodeError, ValueError, KeyError) as exc:
            last_error = exc
            continue
        except Exception as exc:
            last_error = exc
            break

    return ProductListing(
        sku_id=sku_id,
        source_image=str(image_path),
        image_issues=image_issues,
        status=ProductStatus.FAILED,
        error_message=str(last_error) if last_error else "Unknown error",
        confidence=0.0,
    )
