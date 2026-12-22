from pathlib import Path

import pandas as pd

from config.settings import EXPORTS_DIR
from src.schema.models import ProductListing, ProductStatus


def export_meesho_csv(products: list[ProductListing], session_id: str) -> Path:
    rows = []

    for p in products:
        if p.status == ProductStatus.FAILED:
            continue
        rows.append(
            {
                "Product Name": p.title_en,
                "Product Name (Hindi)": p.title_hi,
                "Description": p.meta_description,
                "Category": p.category,
                "Subcategory": p.subcategory,
                "Color": p.attributes.color,
                "Fabric": p.attributes.fabric,
                "Occasion": p.attributes.occasion,
                "Work/Embroidery": p.attributes.work,
                "Pattern": p.attributes.pattern,
                "MRP": "",
                "Selling Price": "",
                "Image 1": "",
                "Image 2": "",
                "Image 3": "",
            }
        )

    df = pd.DataFrame(rows)
    out_path = EXPORTS_DIR / f"{session_id}_meesho.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    return out_path
