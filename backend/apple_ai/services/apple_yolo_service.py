from __future__ import annotations

import io
import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

from ..core.config import (
    ALLOWED_IMAGE_EXTENSIONS,
    CONFIDENCE_THRESHOLD,
    DEFAULT_CLASS_NAMES,
    DEVICE_OVERRIDE,
    MODEL_PATH,
    RESULT_DIR,
    UPLOAD_DIR,
    YOLO_IMAGE_SIZE,
)

try:
    from ultralytics import YOLO
except ImportError:  # pragma: no cover - import guard
    YOLO = None


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PredictionOutcome:
    class_id: int
    disease_name: str
    confidence: float
    top_predictions: List[Dict[str, Any]]
    uploaded_image_name: str
    uploaded_image_path: str
    result_image_name: str
    result_image_path: str
    inference_time_ms: float
    model_name: str
    model_path: str
    device: str
    metadata: Dict[str, Any]


class AppleLeafDiseaseService:
    def __init__(self, model_path: Path = MODEL_PATH, class_names: Optional[List[str]] = None) -> None:
        self.model_path = Path(model_path)
        self.class_names = class_names or DEFAULT_CLASS_NAMES
        self.model: Any = None
        self.loaded = False
        self.device = self._resolve_device()
        self.model_name = self.model_path.stem

    def _resolve_device(self) -> str:
        if DEVICE_OVERRIDE and DEVICE_OVERRIDE != "auto":
            if DEVICE_OVERRIDE.startswith("cuda") and torch.cuda.is_available():
                return DEVICE_OVERRIDE
            if DEVICE_OVERRIDE == "cpu":
                return "cpu"
            logger.warning("Requested device %s is unavailable. Falling back to CPU.", DEVICE_OVERRIDE)
        return "cuda:0" if torch.cuda.is_available() else "cpu"

    def _ensure_runtime_state(self) -> None:
        RESULT_DIR.mkdir(parents=True, exist_ok=True)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    def load_model(self) -> Any:
        if self.loaded and self.model is not None:
            return self.model

        if YOLO is None:
            raise RuntimeError("ultralytics package is not installed")

        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")

        logger.info("Loading Apple YOLO model from %s", self.model_path)
        self.model = YOLO(str(self.model_path))
        self.loaded = True
        logger.info("Apple YOLO model loaded successfully on %s", self.device)
        return self.model

    def is_ready(self) -> bool:
        return self.loaded and self.model is not None

    def _sanitize_filename(self, filename: str, prefix: str) -> str:
        original_name = Path(filename).name if filename else "image.jpg"
        safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", Path(original_name).stem).strip("_.") or prefix
        suffix = Path(original_name).suffix.lower()
        if suffix not in ALLOWED_IMAGE_EXTENSIONS:
            suffix = ".jpg"
        return f"{prefix}_{safe_stem}_{uuid4().hex[:12]}{suffix}"

    def _class_name(self, class_id: int) -> str:
        if 0 <= class_id < len(self.class_names):
            return self.class_names[class_id]
        if self.model is not None and hasattr(self.model, "names"):
            names = getattr(self.model, "names")
            if isinstance(names, dict):
                return str(names.get(class_id, f"Class {class_id}"))
            if isinstance(names, (list, tuple)) and class_id < len(names):
                return str(names[class_id])
        return f"Class {class_id}"

    def _top_predictions_from_probs(self, probs: Any) -> List[Dict[str, Any]]:
        if probs is None:
            return []

        values = probs.data.detach().cpu().numpy() if hasattr(probs, "data") else np.asarray(probs)
        top_count = min(4, len(values))
        sorted_indices = np.argsort(values)[::-1][:top_count]

        return [
            {
                "class_id": int(index),
                "class_name": self._class_name(int(index)),
                "confidence": float(values[index]),
            }
            for index in sorted_indices
        ]

    def _top_predictions_from_single(self, class_id: int, confidence: float) -> List[Dict[str, Any]]:
        return [
            {
                "class_id": int(class_id),
                "class_name": self._class_name(int(class_id)),
                "confidence": float(confidence),
            }
        ]

    def _annotate_image(self, image: Image.Image, title: str, score: float) -> Image.Image:
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)
        font = ImageFont.load_default()

        label = title
        score_label = f"Confidence: {score:.2%}"
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        box_width = max(
            320,
            int(max(draw.textlength(label, font=font), draw.textlength(score_label, font=font)) + 24),
        )
        box_height = 78

        draw.rectangle([(12, 12), (12 + box_width, 12 + box_height)], fill=(16, 24, 40))
        draw.text((24, 20), label, fill=(255, 255, 255), font=font)
        draw.text((24, 38), score_label, fill=(205, 230, 255), font=font)
        draw.text((24, 56), timestamp, fill=(160, 180, 200), font=font)
        return annotated

    def _save_image(self, image: Image.Image, filename: str) -> Path:
        self._ensure_runtime_state()
        output_path = RESULT_DIR / filename
        image.save(output_path, format="JPEG", quality=95, optimize=True)
        return output_path

    def predict(self, image_bytes: bytes, original_filename: str = "image.jpg") -> PredictionOutcome:
        start_time = time.perf_counter()
        model = self.load_model()

        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        uploaded_image_name = self._sanitize_filename(original_filename, "upload")
        result_image_name = self._sanitize_filename(original_filename, "result")

        uploaded_image_path = UPLOAD_DIR / uploaded_image_name
        uploaded_image_path.write_bytes(image_bytes)

        results = model.predict(
            source=image,
            imgsz=YOLO_IMAGE_SIZE,
            conf=CONFIDENCE_THRESHOLD,
            device=self.device,
            verbose=False,
        )[0]

        class_id = 0
        confidence = 0.0
        top_predictions: List[Dict[str, Any]] = []

        if getattr(results, "probs", None) is not None:
            class_id = int(results.probs.top1)
            confidence = float(results.probs.top1conf.item())
            top_predictions = self._top_predictions_from_probs(results.probs)
        elif getattr(results, "boxes", None) is not None and len(results.boxes) > 0:
            box_confidences = results.boxes.conf.detach().cpu().numpy()
            top_box_index = int(np.argmax(box_confidences))
            top_box = results.boxes[top_box_index]
            class_id = int(top_box.cls.item())
            confidence = float(top_box.conf.item())
            top_predictions = self._top_predictions_from_single(class_id, confidence)
        else:
            logger.warning("Model returned no probabilities or boxes; defaulting to Healthy")
            class_id = 0
            confidence = 0.0
            top_predictions = self._top_predictions_from_single(class_id, confidence)

        disease_name = self._class_name(class_id)
        annotated = self._annotate_image(image, disease_name, confidence)
        result_path = self._save_image(annotated, result_image_name)

        inference_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        metadata = {
            "image_size": list(image.size),
            "input_mode": "classification" if getattr(results, "probs", None) is not None else "detection",
            "cuda_available": torch.cuda.is_available(),
            "confidence_threshold": CONFIDENCE_THRESHOLD,
        }

        return PredictionOutcome(
            class_id=class_id,
            disease_name=disease_name,
            confidence=confidence,
            top_predictions=top_predictions,
            uploaded_image_name=uploaded_image_name,
            uploaded_image_path=str(uploaded_image_path),
            result_image_name=result_path.name,
            result_image_path=str(result_path),
            inference_time_ms=inference_time_ms,
            model_name=self.model_name,
            model_path=str(self.model_path),
            device=self.device,
            metadata=metadata,
        )

    def model_info(self) -> Dict[str, Any]:
        model = self.load_model()
        task = getattr(model, "task", "unknown")
        return {
            "model_path": str(self.model_path),
            "loaded": self.is_ready(),
            "device": self.device,
            "task": task,
            "input_size": YOLO_IMAGE_SIZE,
            "class_names": self.class_names,
            "cuda_available": torch.cuda.is_available(),
        }


apple_leaf_service = AppleLeafDiseaseService()
