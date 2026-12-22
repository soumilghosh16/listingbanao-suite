from pathlib import Path

import pandas as pd
import yaml

from config.settings import CONFIG_DIR, EXPORTS_DIR
from src.schema.models import ProductListing, ProductStatus


def _load_amazon_feed_types() -> dict:
    with open(CONFIG_DIR / "categories.yaml", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("amazon_feed_types", {})


def _keywords_from_title(title: str) -> str:
    words = [w.strip(".,!?") for w in title.split() if len(w) > 2]
    return " ".join(words[:10])


def _description(product: ProductListing) -> str:
    bullets = " ".join(product.bullets_en)
    return f"{product.meta_description} {bullets}".strip()


def export_amazon_csv(products: list[ProductListing], session_id: str) -> Path:
    feed_types = _load_amazon_feed_types()
    rows = []

    for p in products:
        if p.status == ProductStatus.FAILED:
            continue
        bullets = (p.bullets_en + [""] * 5)[:5]
        row = {
            "sku": p.sku_id,
            "item_name": p.title_en,
            "product_description": _description(p),
            "bullet_point1": bullets[0],
            "bullet_point2": bullets[1],
            "bullet_point3": bullets[2],
            "bullet_point4": bullets[3],
            "bullet_point5": bullets[4],
            "feed_product_type": feed_types.get(p.subcategory, "ethnic_wear"),
            "item_type": p.category.split(" > ")[-1] if p.category else p.subcategory,
            "color_name": p.attributes.color,
            "material_type": p.attributes.fabric,
            "occasion_type": p.attributes.occasion,
            "main_image_url": "",
            "other_image_url1": "",
            "other_image_url2": "",
            "generic_keywords": _keywords_from_title(p.title_en),
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    out_path = EXPORTS_DIR / f"{session_id}_amazon.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    return out_path
