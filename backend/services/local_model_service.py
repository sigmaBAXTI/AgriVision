from fastapi import APIRouter, UploadFile, File, HTTPException, Query
import os
from PIL import Image
import io
import base64
import numpy as np
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from database_mongo import get_recommended_products
from utils import DISEASE_INFO
import logging

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

# Import apple disease service
from . import apple_disease_service

logger = logging.getLogger(__name__)
router = APIRouter()

# Fixed model to best_cotton.pt instead of keras
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "models",
    "best_cotton.pt"
)

APPLE_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "models",
    "apple_disease_model_fixed.keras"
)

yolo_model = None

# Fallback class names in case the model does not expose names
FALLBACK_CLASSES = ["Healthy", "Multiple Diseases", "Disease A", "Disease B"]

class PredictionResponse(BaseModel):
    crop_name: str
    disease_name: str
    confidence: float
    advice: str
    care_instructions: Optional[List[str]] = None
    watering_advice: Optional[str] = None
    development_stages: Optional[List[str]] = None
    result_image_url: Optional[str] = None
    model_used: Optional[str] = None
    products: Optional[List[dict]] = None
    is_mock: bool = False

def load_yolo_model():
    """Load YOLO model for general plant disease detection"""
    global yolo_model
    if yolo_model is not None:
        return yolo_model
    try:
        if os.path.exists(MODEL_PATH) and YOLO is not None:
            logger.info(f"Loading YOLO model from {MODEL_PATH}")
            yolo_model = YOLO(MODEL_PATH)
            logger.info("✅ YOLO model loaded successfully")
        else:
            logger.error(f"Model file not found or YOLO not installed: {MODEL_PATH}")
    except Exception as e:
        logger.error(f"Error loading YOLO model: {e}")
    return yolo_model

@router.post("/predict", response_model=PredictionResponse)
async def predict_plant_disease(
    file: UploadFile = File(...),
    crop_type: str = Query("auto", description="Crop type: 'apple', 'cotton', or 'auto' for automatic detection")
):
    """
    Predict plant disease from image
    
    Parameters:
    - file: Image file to analyze
    - crop_type: 'apple' for apple leaf disease, 'cotton' for general crops, 'auto' to try apple first
    """
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        
        predicted_class = "Unknown"
        confidence = 0.0
        model_used = "none"
        disease_info = None

        # Check if apple disease service is available (TensorFlow might not be installed)
        apple_service_available = apple_disease_service.TF_AVAILABLE

        # Try apple disease model first if crop_type is apple or auto (and TensorFlow is available)
        if crop_type.lower() in ["apple", "auto"] and apple_service_available:
            logger.info("Attempting apple disease detection...")
            prediction = apple_disease_service.predict_disease(contents)
            
            if prediction is not None:
                # Ensure disease_name is properly mapped
                disease_name = prediction['disease_name']
                class_id = prediction['class_id']
                is_unknown = prediction.get('is_unknown', False)
                
                # Map class ID to proper disease name if needed, but preserve Unknown results
                if not is_unknown and (disease_name.startswith("class") or disease_name.startswith("Unknown")):
                    disease_name = apple_disease_service.APPLE_DISEASE_CLASSES.get(
                        class_id,
                        f"Unknown Disease (Class {class_id})"
                    )
                
                logger.info(f"✅ Apple disease prediction successful: {disease_name}")
                predicted_class = disease_name
                confidence = prediction['confidence']
                model_used = os.path.basename(apple_disease_service.APPLE_MODEL_PATH)
                disease_info = apple_disease_service.get_disease_info(disease_name)
            elif crop_type.lower() == "apple":
                # If user explicitly requested apple model but it failed
                logger.warning("Apple model prediction failed, falling back to YOLO...")
                # Fall through to YOLO fallback instead of raising error
            # else: fallback to YOLO for auto mode
        elif crop_type.lower() == "apple" and not apple_service_available:
            # Apple service not available (TensorFlow missing), fall back to YOLO
            logger.warning("⚠️  Apple disease service not available (TensorFlow not installed), using YOLO fallback...")
            # Fall through to YOLO fallback
        
        # If no prediction yet, try YOLO model (for cotton or other crops)
        if predicted_class == "Unknown":
            logger.info("Using YOLO model for disease detection...")
            yolo_model = load_yolo_model()
            
            if yolo_model is not None:
                try:
                    # Predict using YOLO
                    results = yolo_model(image)[0]
                    if hasattr(results, 'probs') and results.probs is not None:
                        # Classification model
                        class_id = int(results.probs.top1)
                        confidence = float(results.probs.top1conf)
                    else:
                        # Detection model
                        if len(results.boxes) > 0:
                            class_id = int(results.boxes[0].cls[0])
                            confidence = float(results.boxes[0].conf[0])
                        else:
                            class_id = 0
                            confidence = 0.5
                    
                    # Map to model-provided class names if available
                    model_names = getattr(yolo_model, 'names', None)
                    if isinstance(model_names, dict):
                        predicted_class = model_names.get(class_id, FALLBACK_CLASSES[class_id % len(FALLBACK_CLASSES)])
                    elif isinstance(model_names, (list, tuple)):
                        predicted_class = model_names[class_id] if class_id < len(model_names) else FALLBACK_CLASSES[class_id % len(FALLBACK_CLASSES)]
                    else:
                        predicted_class = FALLBACK_CLASSES[class_id % len(FALLBACK_CLASSES)]
                    model_used = os.path.basename(MODEL_PATH)
                    
                except Exception as e:
                    logger.error(f"YOLO inference error: {e}")
            else:
                logger.warning("YOLO model not loaded! Falling back.")
                predicted_class = FALLBACK_CLASSES[0]
                confidence = 0.99
                model_used = "fallback"

        # Create annotated image with prediction
        from PIL import ImageDraw, ImageFont
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)
        label_text = f"{predicted_class} ({confidence:.1%})"
        draw.rectangle([(5, 5), (len(label_text) * 14 + 15, 40)], fill=(0, 128, 0))
        draw.text((10, 10), label_text, fill="white")

        buffered = io.BytesIO()
        annotated.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        base64_image = f"data:image/jpeg;base64,{img_str}"

        # Get disease info if not already retrieved
        if disease_info is None:
            disease_info = DISEASE_INFO.get(predicted_class, {})
            if not disease_info:
                disease_info = {
                    "crop": "Masul",
                    "disease": predicted_class,
                    "advice": "Mahsulotni ekspertga ko'rsating.",
                    "care_instructions": [],
                    "watering_advice": "O'rtacha sug'oring.",
                    "development_stages": []
                }

        response_data = {
            "crop_name": disease_info.get("crop", "Noma'lum"),
            "disease_name": disease_info.get("disease", predicted_class),
            "confidence": float(confidence),
            "advice": disease_info.get("advice", "Mutaxassisga murojaat qiling"),
            "care_instructions": disease_info.get("care_instructions", []),
            "watering_advice": disease_info.get("watering_advice", ""),
            "development_stages": disease_info.get("development_stages", []),
            "result_image_url": base64_image,
            "model_used": model_used,
            "is_mock": False
        }

        recommended_products = await get_recommended_products(predicted_class)
        response_data["products"] = recommended_products

        try:
            from database_mongo import db as mongo_db, mongo_available
            if mongo_available and mongo_db is not None:
                scan_doc = {
                    "crop_name": response_data["crop_name"],
                    "disease_name": response_data["disease_name"],
                    "confidence": response_data["confidence"],
                    "treatment_advice": response_data["advice"],
                    "result_image": base64_image,
                    "care_instructions": response_data.get("care_instructions", []),
                    "watering_advice": response_data.get("watering_advice"),
                    "development_stages": response_data.get("development_stages", []),
                    "products": response_data.get("products", []),
                    "model_used": model_used,
                    "created_at": datetime.utcnow()
                }
                await mongo_db.scan_history.insert_one(scan_doc)
        except Exception as e:
            logger.warning(f"Could not save to database: {e}")

        return response_data

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_scan_history():
    from database_mongo import db as mongo_db, mongo_available
    if not mongo_available or mongo_db is None:
        return []
    try:
        cursor = mongo_db.scan_history.find().sort("created_at", -1).limit(100)
        history = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            history.append(doc)
        return history
    except Exception:
        return []

@router.get("/model-info")
async def get_model_info():
    """Get information about available models"""
    yolo_model = load_yolo_model()
    apple_info = apple_disease_service.get_model_info()
    
    yolo_names = None
    if yolo_model is not None:
        yolo_names = getattr(yolo_model, 'names', None)
    
    return {
        "models": {
            "yolo": {
                "path": MODEL_PATH,
                "loaded": yolo_model is not None,
                "classes": yolo_names or FALLBACK_CLASSES,
            },
            "apple_disease": {
                "path": apple_info["model_path"],
                "loaded": apple_info["model_loaded"],
                "classes": apple_info["classes"],
                "input_shape": apple_info["input_shape"],
                "output_shape": apple_info["output_shape"],
            }
        }
    }

@router.post("/predict-debug")
async def predict_debug(file: UploadFile = File(...)):
    """
    Debug endpoint: Try all preprocessing methods and return results for each
    Useful for diagnosing model issues
    """
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        
        logger.info("DEBUG: Starting debug prediction")
        logger.info(f"DEBUG: Image size: {image.size}")
        
        # Check if apple model loads
        model = apple_disease_service.load_apple_model()
        if model is None:
            return {
                "error": "Apple model failed to load",
                "status": "failed"
            }
        
        logger.info(f"DEBUG: Model loaded - input shape: {model.input_shape}, output shape: {model.output_shape}")
        
        # Try different preprocessing methods
        methods_results = {}
        preprocessing_methods = ["normalize01", "standardize", "imagenet", "raw"]
        
        for method in preprocessing_methods:
            try:
                logger.debug(f"DEBUG: Trying method: {method}")
                image_array = apple_disease_service.preprocess_image(image, method=method)
                predictions = model.predict(image_array, verbose=0)
                
                class_idx = np.argmax(predictions[0])
                confidence = float(predictions[0][class_idx])
                variance = float(np.var(predictions[0]))
                pred_sum = float(np.sum(predictions[0]))
                
                methods_results[method] = {
                    "class_id": int(class_idx),
                    "disease_name": apple_disease_service.APPLE_DISEASE_CLASSES.get(class_idx, f"Unknown"),
                    "confidence": confidence,
                    "variance": variance,
                    "sum": pred_sum,
                    "all_predictions": {
                        apple_disease_service.APPLE_DISEASE_CLASSES.get(i, f"Class {i}"): float(predictions[0][i])
                        for i in range(len(predictions[0]))
                    }
                }
                logger.debug(f"DEBUG: Method {method} result: {methods_results[method]}")
                
            except Exception as e:
                logger.error(f"DEBUG: Method {method} failed: {e}")
                methods_results[method] = {"error": str(e)}
        
        # Find best method (highest variance = most confident/varied predictions)
        best_method = max(
            [(m, r) for m, r in methods_results.items() if "error" not in r],
            key=lambda x: x[1].get("variance", -1),
            default=("unknown", {})
        )
        
        return {
            "status": "success",
            "image_size": image.size,
            "model_info": {
                "input_shape": str(model.input_shape),
                "output_shape": str(model.output_shape),
            },
            "methods_results": methods_results,
            "best_method": best_method[0] if best_method[0] != "unknown" else "none",
            "best_result": best_method[1] if best_method[0] != "unknown" else {}
        }
    
    except Exception as e:
        logger.error(f"Debug prediction error: {e}")
        import traceback
        traceback.print_exc()
        return {
            "error": str(e),
            "status": "failed"
        }
