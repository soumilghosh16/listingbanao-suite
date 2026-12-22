import io
import zipfile
from pathlib import Path

from config.settings import SUPPORTED_EXTENSIONS


def _is_image(path: Path) -> bool:
    return path.suffix.lower() in SUPPORTED_EXTENSIONS


def _sku_from_filename(path: Path) -> str:
    stem = path.stem.strip()
    return stem if stem else f"SKU_{path.name}"


def load_images_from_paths(paths: list[Path]) -> list[tuple[str, Path]]:
    """Return list of (sku_id, image_path) from file paths."""
    images: list[tuple[str, Path]] = []
    seen_skus: set[str] = set()

    for path in sorted(paths):
        if not path.is_file() or not _is_image(path):
            continue
        sku = _sku_from_filename(path)
        if sku in seen_skus:
            sku = f"{sku}_{len(seen_skus)}"
        seen_skus.add(sku)
        images.append((sku, path))

    return images


def load_images_from_directory(directory: Path) -> list[tuple[str, Path]]:
    paths = [p for p in directory.rglob("*") if p.is_file()]
    return load_images_from_paths(paths)


def load_images_from_zip(zip_bytes: bytes, extract_to: Path) -> list[tuple[str, Path]]:
    extract_to.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for member in zf.namelist():
            if member.endswith("/"):
                continue
            member_path = Path(member)
            if not _is_image(member_path):
                continue
            target = extract_to / member_path.name
            # Handle duplicate names from nested folders
            counter = 1
            while target.exists():
                target = extract_to / f"{member_path.stem}_{counter}{member_path.suffix}"
                counter += 1
            with zf.open(member) as src, open(target, "wb") as dst:
                dst.write(src.read())
            paths.append(target)

    return load_images_from_paths(paths)
