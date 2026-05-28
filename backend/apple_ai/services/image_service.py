from pathlib import Path
from uuid import uuid4


class TempImageService:
    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def unique_name(self, prefix: str, original_name: str = "image.jpg") -> str:
        suffix = Path(original_name).suffix.lower() or ".jpg"
        stem = Path(original_name).stem or prefix
        return f"{prefix}_{stem}_{uuid4().hex[:12]}{suffix}"
