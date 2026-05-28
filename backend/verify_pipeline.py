import os
import io
from PIL import Image
import torch
from ultralytics import YOLO
from transformers import AutoModelForImageClassification, AutoFeatureExtractor

# Test configuration
MODEL_NAME = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
DETECTION_MODEL_NAME = "yolov8x.pt"
SAMPLE_IMAGE_PATH = "sample_leaf.jpg"

def test_pipeline():
    print("--- Starting Pipeline Verification ---")
    
    # 1. Load Detection Model
    print(f"Loading Detection Model: {DETECTION_MODEL_NAME}")
    detection_model = YOLO(DETECTION_MODEL_NAME)
    
    # 2. Load Classification Model
    print(f"Loading Classification Model: {MODEL_NAME}")
    model = AutoModelForImageClassification.from_pretrained(MODEL_NAME)
    feature_extractor = AutoFeatureExtractor.from_pretrained(MODEL_NAME)
    
    if not os.path.exists(SAMPLE_IMAGE_PATH):
        print(f"Error: {SAMPLE_IMAGE_PATH} not found.")
        return

    # 3. Open Image
    original_image = Image.open(SAMPLE_IMAGE_PATH).convert("RGB")
    
    # 4. Stage 1: Detection
    results = detection_model(original_image)
    if len(results) > 0 and len(results[0].boxes) > 0:
        best_box = results[0].boxes[0]
        x1, y1, x2, y2 = best_box.xyxy[0].tolist()
        target_image = original_image.crop((x1, y1, x2, y2))
        print(f"Success: Detection found and image cropped to {x1, y1, x2, y2}")
    else:
        print("Warning: No detection found, using original image.")
        target_image = original_image

    # 5. Stage 2: Classification
    inputs = feature_extractor(images=target_image, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)
        preds = outputs.logits.softmax(dim=-1)
        confidence = preds.max().item()
        class_id = preds.argmax().item()
        label = model.config.id2label[class_id]
        
    print(f"Success: Classification result: {label} (Conf: {confidence:.4f})")
    print("--- Verification Complete ---")

if __name__ == "__main__":
    test_pipeline()
