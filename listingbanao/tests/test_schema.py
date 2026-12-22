from src.schema.models import ProductAttributes, ProductListing, ProductStatus


def test_product_listing_trims_bullets():
    listing = ProductListing(
        sku_id="SKU_001",
        source_image="/tmp/test.jpg",
        bullets_en=["a", "b", "c", "d", "e", "f"],
        bullets_hi=["१", "२", "३", "४", "५", "६"],
    )
    assert len(listing.bullets_en) == 5
    assert len(listing.bullets_hi) == 5


def test_mark_edited():
    listing = ProductListing(sku_id="SKU_001", source_image="/tmp/test.jpg")
    listing.mark_edited()
    assert listing.status == ProductStatus.EDITED


def test_attributes_defaults():
    attrs = ProductAttributes()
    assert attrs.color == ""
    assert attrs.fabric == ""
