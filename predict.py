"""Inference script for Apple leaf disease classification.

Usage:
    python predict.py --image PATH_TO_IMAGE [--model PATH_TO_MODEL]

The script loads a Keras .h5 model, preprocesses an input image to 256x256
RGB normalized tensor, runs prediction, and prints the predicted class and
confidence percentage.
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Tuple, Sequence

import numpy as np
from PIL import Image

import tensorflow as tf

from class_labels import LABELS


def load_model(path: str) -> tf.keras.Model:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Model file not found: {path}")
    try:
        model = tf.keras.models.load_model(path, compile=False)
        return model
    except Exception as exc:
        raise RuntimeError(f"Failed to load model: {exc}") from exc


def preprocess_image(image_path: str, target_size: Tuple[int, int] = (256, 256)) -> np.ndarray:
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")
    try:
        with Image.open(image_path) as img:
            img = img.convert("RGB")
            img = img.resize(target_size, Image.BILINEAR)
            arr = np.asarray(img).astype(np.float32) / 255.0
            arr = np.expand_dims(arr, axis=0)
            return arr
    except Exception as exc:
        raise RuntimeError(f"Failed to preprocess image: {exc}") from exc


def predict_image(model: tf.keras.Model, image_tensor: np.ndarray, labels: Sequence[str]) -> Tuple[str, float]:
    preds = model.predict(image_tensor)
    # Handle common output shapes
    if preds.ndim == 2 and preds.shape[0] == 1:
        probs = preds[0]
    else:
        probs = np.asarray(preds).flatten()

    if probs.size == 0:
        raise RuntimeError("Model returned empty predictions")

    idx = int(np.argmax(probs))
    confidence = float(probs[idx]) * 100.0
    label = labels[idx] if idx < len(labels) else f"class_{idx}"
    return label, confidence


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Apple leaf disease prediction using a Keras .h5 model")
    p.add_argument("--image", required=True, help="Path to input image")
    p.add_argument(
        "--model",
        default="/home/sigma/.var/app/org.telegram.desktop/data/TelegramDesktop/tdata/temp_data/BMI/models/apple_model.h5",
        help="Path to Keras .h5 model (default: built-in path)",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()

    try:
        model = load_model(args.model)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    try:
        tensor = preprocess_image(args.image)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 3

    try:
        label, confidence = predict_image(model, tensor, LABELS)
    except Exception as exc:
        print(f"Prediction error: {exc}", file=sys.stderr)
        return 4

    print("Prediction Result:")
    print("------------------")
    print(f"Disease: {label}")
    print(f"Confidence: {confidence:.2f} %")

    return 0


if __name__ == "__main__":
    # Reduce TensorFlow logging verbosity in console
    try:
        tf.get_logger().setLevel("ERROR")
    except Exception:
        pass
    raise SystemExit(main())
