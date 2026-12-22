from pathlib import Path

import pytest
from PIL import Image

from src.image_qc.checker import adjust_confidence_for_issues, check_image


def _make_test_image(path: Path, size: tuple[int, int] = (1000, 1000)) -> None:
    img = Image.new("RGB", size, color=(200, 100, 100))
    img.save(path, format="JPEG", quality=95)


def test_check_image_ok(tmp_path):
    img_path = tmp_path / "good.jpg"
    _make_test_image(img_path)
    issues = check_image(img_path)
    assert "unreadable" not in issues


def test_check_image_low_resolution(tmp_path):
    img_path = tmp_path / "small.jpg"
    _make_test_image(img_path, size=(400, 400))
    issues = check_image(img_path)
    assert "low_resolution" in issues


def test_adjust_confidence_penalty():
    conf = adjust_confidence_for_issues(0.9, ["blurry", "low_resolution"])
    assert conf == pytest.approx(0.55)
