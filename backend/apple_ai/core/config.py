from pathlib import Path
import os


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent

MODEL_FILENAME = os.getenv("APPLE_MODEL_FILENAME", "apple_leaf_disease_model.pt")
MODEL_PATH = Path(os.getenv("APPLE_MODEL_PATH", str(PROJECT_ROOT / "models" / MODEL_FILENAME)))

TEMP_DIR = BACKEND_DIR / "temp"
UPLOAD_DIR = TEMP_DIR / "uploads"
RESULT_DIR = TEMP_DIR / "results"
LOG_DIR = BACKEND_DIR / "logs"

API_PREFIX = "/api/v1/apple"
API_TITLE = "Apple Leaf Disease Detection API"
API_VERSION = "1.0.0"

DEFAULT_CLASS_NAMES = [
    "Healthy",
    "Apple Scab",
    "Black Rot",
    "Cedar Apple Rust",
]

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
MAX_UPLOAD_SIZE_MB = int(os.getenv("APPLE_MAX_UPLOAD_MB", "20"))
CONFIDENCE_THRESHOLD = float(os.getenv("APPLE_CONFIDENCE_THRESHOLD", "0.25"))
YOLO_IMAGE_SIZE = int(os.getenv("APPLE_IMG_SIZE", "640"))
DEVICE_OVERRIDE = os.getenv("APPLE_DEVICE", "auto").strip().lower()


def ensure_runtime_directories() -> None:
    for directory in (TEMP_DIR, UPLOAD_DIR, RESULT_DIR, LOG_DIR):
        directory.mkdir(parents=True, exist_ok=True)
