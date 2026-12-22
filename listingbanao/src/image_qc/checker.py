from pathlib import Path

import cv2

from config.settings import BLUR_THRESHOLD, MIN_FILE_SIZE_KB, MIN_RESOLUTION


def check_image(image_path: Path) -> list[str]:
    """Return list of quality issue labels for an image."""
    issues: list[str] = []

    file_size_kb = image_path.stat().st_size / 1024
    if file_size_kb < MIN_FILE_SIZE_KB:
        issues.append("low_file_size")

    img = cv2.imread(str(image_path))
    if img is None:
        issues.append("unreadable")
        return issues

    height, width = img.shape[:2]
    if width < MIN_RESOLUTION or height < MIN_RESOLUTION:
        issues.append("low_resolution")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    if laplacian_var < BLUR_THRESHOLD:
        issues.append("blurry")

    return issues


def adjust_confidence_for_issues(base_confidence: float, issues: list[str]) -> float:
    penalty = 0.0
    if "blurry" in issues:
        penalty += 0.2
    if "low_resolution" in issues:
        penalty += 0.15
    if "low_file_size" in issues:
        penalty += 0.1
    if "unreadable" in issues:
        penalty += 0.5
    return max(0.0, min(1.0, base_confidence - penalty))
