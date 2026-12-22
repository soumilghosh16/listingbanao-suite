from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
PROMPTS_DIR = BASE_DIR / "prompts"
SESSIONS_DIR = BASE_DIR / "sessions"
EXPORTS_DIR = BASE_DIR / "exports"
SAMPLE_IMAGES_DIR = BASE_DIR / "sample_images"

GEMINI_MODEL = "gemini-3.6-flash"
MAX_IMAGES_PER_BATCH = 500
MAX_IMAGE_DIMENSION = 1024
BLUR_THRESHOLD = 100.0
MIN_RESOLUTION = 800
MIN_FILE_SIZE_KB = 50

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

SESSIONS_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)
SAMPLE_IMAGES_DIR.mkdir(exist_ok=True)
