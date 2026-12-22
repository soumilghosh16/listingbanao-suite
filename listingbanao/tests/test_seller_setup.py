import json

from src.gemini_models import is_listing_model, sort_models_newest_first
from src.seller_setup import (
    clear_gemini_key,
    license_is_active,
    load_gemini_key,
    load_selected_model,
    save_gemini_key,
    save_selected_model,
)


def test_gemini_key_roundtrip_and_license_gate(tmp_path, monkeypatch):
    monkeypatch.setenv("LISTINGBANAO_DATA_DIR", str(tmp_path))

    assert license_is_active() is False
    assert load_gemini_key() == ""

    (tmp_path / "license.json").write_text(
        json.dumps({"activation_token": "token", "license_key": "LB-TEST"}),
        encoding="utf-8",
    )
    assert license_is_active() is True

    save_gemini_key("  seller-key  ")
    saved = json.loads((tmp_path / "gemini.json").read_text(encoding="utf-8"))
    assert saved["api_key"] == "seller-key"
    assert saved["model"] == ""
    assert load_gemini_key() == "seller-key"

    save_selected_model("gemini-2.5-flash")
    assert load_selected_model() == "gemini-2.5-flash"
    assert load_gemini_key() == "seller-key"

    save_selected_model("gemini-3.6-flash")
    assert load_selected_model() == "gemini-3.6-flash"

    clear_gemini_key()
    assert load_gemini_key() == ""
    assert load_selected_model() == ""


def test_listing_model_filter_keeps_current_gemini_generators():
    assert is_listing_model("models/gemini-2.5-flash", ["generateContent"])
    assert is_listing_model("gemini-3.6-flash", ["generate_content"])
    assert not is_listing_model("models/gemini-embedding-001", ["embedContent"])
    assert not is_listing_model("models/imagen-4.0-generate-001", ["predict"])
    assert not is_listing_model("models/gemini-2.5-flash", ["countTokens"])

    ordered = sort_models_newest_first(
        ["gemini-2.0-flash", "gemini-3.6-flash", "gemini-2.5-flash", "gemini-2.5-flash"]
    )
    assert ordered[0] == "gemini-3.6-flash"
    assert ordered == ["gemini-3.6-flash", "gemini-2.5-flash", "gemini-2.0-flash"]
