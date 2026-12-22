import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dotenv import load_dotenv

from config.settings import GEMINI_MODEL, MAX_IMAGES_PER_BATCH, SESSIONS_DIR
from src.export.amazon_in import export_amazon_csv
from src.export.meesho import export_meesho_csv
from src.gemini_models import fetch_supported_models
from src.generator.listing_generator import GeminiClient, generate_listing_for_image
from src.image_qc.checker import check_image
from src.ingestion.loader import load_images_from_paths, load_images_from_zip
from src.schema.models import ProductListing, ProductStatus, SessionData
from src.seller_setup import (
    clear_gemini_key,
    license_is_active,
    load_gemini_key,
    load_selected_model,
    save_gemini_key,
    save_selected_model,
)
from src.session.store import list_sessions, load_session, new_session_id, save_session

load_dotenv()

st.set_page_config(
    page_title="ListingBanao",
    page_icon="🛍️",
    layout="wide",
)

st.title("🛍️ ListingBanao")
st.caption("Women's ethnic wear → Hindi + English listings → Amazon / Meesho CSV")

if not license_is_active():
    st.info(
        "Enter your email and license key in the ListingBanao activation window first. "
        "This screen asks for your Gemini API key only after that."
    )
    st.stop()

if not load_gemini_key():
    st.subheader("Gemini API key")
    st.markdown(
        "Listings are generated with **your** Google Gemini key. "
        "After this key is saved, you can pick a model from the ones Google currently supports."
    )
    gemini_key = st.text_input("Gemini API key", type="password", placeholder="Paste your key")
    if st.button("Save key", type="primary"):
        if not gemini_key.strip():
            st.error("Paste the Gemini API key from Google AI Studio.")
        else:
            save_gemini_key(gemini_key)
            st.rerun()
    st.stop()


def _init_state() -> None:
    if "session" not in st.session_state:
        st.session_state.session = SessionData(session_id=new_session_id())


_init_state()
session: SessionData = st.session_state.session


def _model_choices(api_key: str) -> tuple[list[str], str | None]:
    key_id = hashlib.sha256(api_key.encode()).hexdigest()
    cached = st.session_state.get("gemini_models")
    cached_for = st.session_state.get("gemini_models_key")
    if cached and cached_for == key_id:
        return cached, st.session_state.get("gemini_models_error")

    error = None
    try:
        with st.spinner("Checking Gemini models Google supports..."):
            models = fetch_supported_models(api_key)
    except Exception as exc:
        models = []
        error = str(exc)
    if not models:
        fallback = load_selected_model() or GEMINI_MODEL
        models = [fallback]
        error = error or "Google did not return any Gemini models that can generate listings."
    st.session_state.gemini_models = models
    st.session_state.gemini_models_key = key_id
    st.session_state.gemini_models_error = error
    return models, error


with st.sidebar:
    st.header("Settings")
    st.markdown("**Vertical:** Women's Ethnic Wear")
    st.markdown("**Language:** Hinglish + Hindi")

    model_options, model_error = _model_choices(load_gemini_key())
    selected = load_selected_model()
    if selected not in model_options:
        selected = model_options[0]
        save_selected_model(selected)
    if "gemini_model_choice" not in st.session_state or st.session_state.gemini_model_choice not in model_options:
        st.session_state.gemini_model_choice = selected

    st.selectbox("Gemini model", model_options, key="gemini_model_choice")
    if st.session_state.gemini_model_choice != load_selected_model():
        save_selected_model(st.session_state.gemini_model_choice)
    st.caption("Checked against Google. The next listing uses the model selected here.")
    if model_error:
        st.warning(model_error)
    if st.button("Refresh models"):
        st.session_state.pop("gemini_models", None)
        st.session_state.pop("gemini_models_key", None)
        st.session_state.pop("gemini_models_error", None)
        st.rerun()
    if st.button("Change Gemini key"):
        clear_gemini_key()
        st.session_state.pop("gemini_models", None)
        st.session_state.pop("gemini_models_key", None)
        st.session_state.pop("gemini_models_error", None)
        st.session_state.pop("gemini_model_choice", None)
        st.rerun()

    saved = list_sessions()
    if saved:
        selected = st.selectbox("Load saved session", ["—"] + saved)
        if selected != "—" and st.button("Load session"):
            st.session_state.session = load_session(selected)
            st.rerun()

    if st.button("New session"):
        st.session_state.session = SessionData(session_id=new_session_id())
        st.rerun()

    st.divider()
    st.markdown("**फोटो अपलोड करें**")
    st.markdown("Upload product photos as ZIP or individual images.")


col_upload, col_info = st.columns([2, 1])

with col_upload:
    uploaded = st.file_uploader(
        "Upload photos (ZIP or images)",
        type=["zip", "jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
    )

with col_info:
    st.metric("Products in session", len(session.products))
    if session.products:
        failed = sum(1 for p in session.products if p.status == ProductStatus.FAILED)
        low_conf = sum(
            1 for p in session.products
            if p.confidence < 0.7 and p.status != ProductStatus.FAILED
        )
        st.metric("Low confidence", low_conf)
        st.metric("Failed", failed)


def _collect_images(uploaded_files) -> list[tuple[str, Path]]:
    if not uploaded_files:
        return []

    temp_dir = SESSIONS_DIR / f"upload_{session.session_id}"
    temp_dir.mkdir(parents=True, exist_ok=True)
    images: list[tuple[str, Path]] = []

    for f in uploaded_files:
        if f.name.lower().endswith(".zip"):
            images.extend(load_images_from_zip(f.read(), temp_dir))
        else:
            target = temp_dir / f.name
            with open(target, "wb") as out:
                out.write(f.read())
            images.extend(load_images_from_paths([target]))

    seen: set[str] = set()
    unique: list[tuple[str, Path]] = []
    for sku, path in images:
        key = str(path.resolve())
        if key not in seen:
            seen.add(key)
            unique.append((sku, path))
    return unique[:MAX_IMAGES_PER_BATCH]


if uploaded and st.button("Generate listings", type="primary"):
    images = _collect_images(uploaded)
    if not images:
        st.error("No valid images found in upload.")
    else:
        try:
            client = GeminiClient(model=load_selected_model())
        except ValueError as exc:
            st.error(str(exc))
            st.info("Use **Change Gemini key** in the sidebar and paste a valid key.")
        else:
            progress = st.progress(0, text="Processing images...")
            results: list[ProductListing] = []

            for i, (sku, path) in enumerate(images):
                progress.progress(
                    (i + 1) / len(images),
                    text=f"Processing {i + 1}/{len(images)}: {sku}",
                )
                issues = check_image(path)
                listing = generate_listing_for_image(client, sku, path, issues)
                results.append(listing)

            session.products = results
            session.session_id = new_session_id()
            save_session(session)
            st.session_state.session = session
            progress.empty()
            st.success(f"Generated {len(results)} listings.")
            st.rerun()


if session.products:
    st.divider()
    st.subheader("Review listings")

    filter_mode = st.radio(
        "Filter",
        ["All", "Low confidence", "Image issues", "Failed"],
        horizontal=True,
    )

    filtered = session.products
    if filter_mode == "Low confidence":
        filtered = [
            p for p in session.products
            if p.confidence < 0.7 and p.status != ProductStatus.FAILED
        ]
    elif filter_mode == "Image issues":
        filtered = [p for p in session.products if p.image_issues]
    elif filter_mode == "Failed":
        filtered = [p for p in session.products if p.status == ProductStatus.FAILED]

    def _text(label: str, value: str, key: str) -> str:
        # Key includes the session so a new generation replaces stale empty fields.
        state_key = f"{session.session_id}:{key}"
        if state_key not in st.session_state:
            st.session_state[state_key] = value
        return st.text_input(label, key=state_key)

    def _area(label: str, value: str, key: str) -> str:
        state_key = f"{session.session_id}:{key}"
        if state_key not in st.session_state:
            st.session_state[state_key] = value
        return st.text_area(label, key=state_key)

    for product in filtered:
        field = product.sku_id
        with st.expander(
            f"{product.sku_id} — {product.title_en or 'Failed'} "
            f"(conf: {product.confidence:.2f})",
            expanded=False,
        ):
            c1, c2 = st.columns([1, 2])
            with c1:
                if Path(product.source_image).exists():
                    st.image(product.source_image, width="stretch")
                if product.image_issues:
                    st.warning("Issues: " + ", ".join(product.image_issues))
                if product.error_message:
                    st.error(product.error_message)

            with c2:
                title_en = _text("Title (EN/Hinglish)", product.title_en, f"{field}:title_en")
                title_hi = _text("Title (Hindi)", product.title_hi, f"{field}:title_hi")
                category = _text("Category", product.category, f"{field}:category")
                subcategory = _text("Subcategory", product.subcategory, f"{field}:subcategory")
                color = _text("Color", product.attributes.color, f"{field}:color")
                fabric = _text("Fabric", product.attributes.fabric, f"{field}:fabric")
                occasion = _text("Occasion", product.attributes.occasion, f"{field}:occasion")
                meta = _area("Meta description", product.meta_description, f"{field}:meta")
                bullets_en = _area(
                    "Bullets (EN, one per line)",
                    "\n".join(product.bullets_en),
                    f"{field}:bullets_en",
                )
                bullets_hi = _area(
                    "Bullets (HI, one per line)",
                    "\n".join(product.bullets_hi),
                    f"{field}:bullets_hi",
                )

                if st.button("Save edits", key=f"{session.session_id}:{field}:save"):
                    orig = next(p for p in session.products if p.sku_id == product.sku_id)
                    orig.title_en = title_en
                    orig.title_hi = title_hi
                    orig.category = category
                    orig.subcategory = subcategory
                    orig.attributes.color = color
                    orig.attributes.fabric = fabric
                    orig.attributes.occasion = occasion
                    orig.meta_description = meta
                    orig.bullets_en = [b.strip() for b in bullets_en.splitlines() if b.strip()]
                    orig.bullets_hi = [b.strip() for b in bullets_hi.splitlines() if b.strip()]
                    orig.mark_edited()
                    save_session(session)
                    st.success("Saved.")

    st.divider()
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        if st.button("Save session"):
            save_session(session)
            st.success(f"Session saved: {session.session_id}")

    with col_b:
        if st.button("Export Amazon CSV"):
            path = export_amazon_csv(session.products, session.session_id)
            with open(path, "rb") as f:
                st.download_button(
                    "Download Amazon CSV",
                    f,
                    file_name=path.name,
                    mime="text/csv",
                )

    with col_c:
        if st.button("Export Meesho CSV"):
            path = export_meesho_csv(session.products, session.session_id)
            with open(path, "rb") as f:
                st.download_button(
                    "Download Meesho CSV",
                    f,
                    file_name=path.name,
                    mime="text/csv",
                )

else:
    st.info("Upload product photos and click **Generate listings** to start.")
