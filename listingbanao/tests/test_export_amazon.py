from src.export.amazon_in import export_amazon_csv
from src.export.meesho import export_meesho_csv
from src.schema.models import ProductAttributes, ProductListing


def _sample_product() -> ProductListing:
    return ProductListing(
        sku_id="SAREE_001",
        source_image="/tmp/saree.jpg",
        title_en="Red Georgette Saree with Zari Border",
        title_hi="लाल जॉर्जेट साड़ी जरी बॉर्डर के साथ",
        category="Women > Ethnic Wear > Sarees",
        subcategory="Saree",
        attributes=ProductAttributes(
            color="Red",
            fabric="Georgette",
            occasion="Wedding",
        ),
        bullets_en=["Premium georgette fabric", "Elegant zari border"],
        bullets_hi=["प्रीमियम जॉर्जेट", "सुंदर जरी बॉर्डर"],
        meta_description="Beautiful red georgette saree for weddings",
        confidence=0.9,
    )


def test_export_amazon_csv(tmp_path, monkeypatch):
    monkeypatch.setattr("src.export.amazon_in.EXPORTS_DIR", tmp_path)
    path = export_amazon_csv([_sample_product()], "test_session")
    assert path.exists()
    content = path.read_text(encoding="utf-8-sig")
    assert "SAREE_001" in content
    assert "Red Georgette" in content


def test_export_meesho_csv(tmp_path, monkeypatch):
    monkeypatch.setattr("src.export.meesho.EXPORTS_DIR", tmp_path)
    path = export_meesho_csv([_sample_product()], "test_session")
    assert path.exists()
    content = path.read_text(encoding="utf-8-sig")
    assert "Product Name" in content
    assert "लाल" in content
