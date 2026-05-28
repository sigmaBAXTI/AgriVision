"""
Apple Disease Detection Service using Keras Model
Processes apple leaf images and predicts diseases
"""
import os
import numpy as np
from PIL import Image
import io
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

try:
    import tensorflow as tf
    from tensorflow import keras
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    logger.warning("TensorFlow not available - apple disease detection will not work")

# Model path
APPLE_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "models",
    os.getenv("APPLE_MODEL_FILENAME", "apple_disease_model_last.keras")
)

CONFIDENCE_THRESHOLD = float(os.getenv("APPLE_CONFIDENCE_THRESHOLD", "0.7"))

# Apple disease class labels (adjust based on your model's actual classes)
APPLE_DISEASE_CLASSES = {
    0: "Healthy Apple",
    1: "Apple with Black Rot",
    2: "Cedar Apple Rust",
    3: "Apple Scab",
}

# Global model instance
apple_model = None
model_loaded = False


def load_apple_model():
    """
    Load the Keras apple disease model
    Returns the model or None if loading fails
    """
    global apple_model, model_loaded
    
    if model_loaded:
        return apple_model
    
    if not TF_AVAILABLE:
        logger.error("TensorFlow is not installed")
        model_loaded = True
        return None
    
    if not os.path.exists(APPLE_MODEL_PATH):
        logger.error(f"Apple model not found at {APPLE_MODEL_PATH}")
        model_loaded = True
        return None
    
    try:
        logger.info(f"Loading apple disease model from {APPLE_MODEL_PATH}")
        apple_model = keras.models.load_model(APPLE_MODEL_PATH)
        logger.info("✅ Apple disease model loaded successfully")
        model_loaded = True
        
        # Log model info
        logger.info(f"Model input shape: {apple_model.input_shape}")
        logger.info(f"Model output shape: {apple_model.output_shape}")
        
        # Check output layer
        output_layer = apple_model.layers[-1]
        if hasattr(output_layer, 'activation'):
            logger.info(f"Output activation: {output_layer.activation.__name__ if output_layer.activation else 'None'}")
        
        return apple_model
    except Exception as e:
        logger.error(f"❌ Failed to load apple disease model: {e}")
        import traceback
        traceback.print_exc()
        model_loaded = True
        return None


def _validate_predictions(predictions: np.ndarray) -> Tuple[int, float]:
    """
    Validate and fix model predictions
    Handles cases where model might return unexpected formats
    
    Args:
        predictions: Raw model output array
    
    Returns:
        Tuple of (class_id, confidence)
    """
    # Handle 1D output (single value)
    if predictions.ndim == 1:
        logger.warning(f"⚠️  Model returned 1D output: {predictions}")
        if len(predictions) == 1:
            # Binary or regression output
            if predictions[0] >= 0.5:
                return 1, predictions[0]
            else:
                return 0, predictions[0]
        elif len(predictions) == 2:
            # Binary classification
            class_id = np.argmax(predictions)
            confidence = np.max(predictions)
            logger.warning(f"  Treating as binary: class {class_id}, confidence {confidence}")
            return int(class_id), float(confidence)
    
    # Handle 2D output (batch of predictions)
    if predictions.ndim == 2:
        predictions = predictions[0]
    
    # Ensure we have proper probabilities
    if len(predictions) > 0:
        # Check if predictions sum to ~1 (softmax)
        pred_sum = np.sum(predictions)
        if abs(pred_sum) < 1e-6:
            logger.warning(f"⚠️  Model output sums to zero: {predictions}")
            # All zeros - probably a bad prediction
            return 0, 0.25  # Default guess
        
        # Check if all values are identical
        if np.allclose(predictions, predictions[0], rtol=1e-5):
            logger.warning(f"⚠️  Model output is uniform: {predictions}")
            # Uniform output - model might not be trained
            class_id = np.argmax(predictions)
            confidence = float(predictions[0])
        else:
            class_id = np.argmax(predictions)
            confidence = np.max(predictions)
        
        return int(class_id), float(confidence)
    
    # Fallback
    logger.error(f"Could not parse predictions: {predictions}")
    return 0, 0.25


def preprocess_image(image: Image.Image, target_size: Tuple[int, int] = (224, 224), method: str = "auto") -> np.ndarray:
    """
    Preprocess image for model inference
    
    Args:
        image: PIL Image
        target_size: Target size for the model (default 224x224 for MobileNet/EfficientNet)
        method: Preprocessing method - "auto", "imagenet", "normalize01", "standardize", or "raw"
    
    Returns:
        Preprocessed numpy array ready for model inference
    """
    # Resize image
    image = image.resize(target_size, Image.Resampling.LANCZOS)
    
    # Convert to numpy array
    image_array = np.array(image, dtype=np.float32)
    
    # Apply preprocessing based on method
    if method == "imagenet":
        # ImageNet normalization: subtract mean, divide by std
        mean = np.array([123.68, 116.779, 103.939])
        std = np.array([58.395, 57.12, 57.375])  # Correct ImageNet std
        image_array = (image_array - mean) / std
        logger.debug(f"Used ImageNet normalization")
    
    elif method == "normalize01":
        # Normalize to [0, 1]
        image_array = image_array / 255.0
        logger.debug(f"Used 0-1 normalization")
    
    elif method == "standardize":
        # Standardize: (x - mean) / std for the image itself
        mean = image_array.mean()
        std = image_array.std() + 1e-7
        image_array = (image_array - mean) / std
        logger.debug(f"Used Z-score standardization")
    
    elif method == "raw":
        # No normalization, just convert to float
        logger.debug(f"Used raw (no normalization)")
    
    else:  # auto - try to detect best method
        # Default to 0-1 normalization for modern models
        image_array = image_array / 255.0
        logger.debug(f"Used auto mode (0-1 normalization)")
    
    # Add batch dimension
    image_array = np.expand_dims(image_array, axis=0)
    
    return image_array


def predict_disease(
    image_bytes: bytes,
    auto_fix: bool = True,
    confidence_threshold: Optional[float] = None,
) -> Optional[Dict]:
    """
    Predict apple disease from image bytes
    Tries multiple preprocessing methods if single method fails
    
    Args:
        image_bytes: Image file bytes
        auto_fix: Automatically try to fix/adapt to model output
    
    Returns:
        Dictionary with prediction results or None if prediction fails
    """
    try:
        # Load model
        model = load_apple_model()
        if model is None:
            logger.error("Model not available")
            return None
        
        # Load image
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        logger.debug(f"Image loaded: size={image.size}")
        
        # Try different preprocessing methods
        preprocessing_methods = ["normalize01", "standardize", "imagenet", "raw"]
        best_prediction = None
        
        for method in preprocessing_methods:
            try:
                logger.debug(f"Trying preprocessing method: {method}")
                image_array = preprocess_image(image, method=method)
                
                # Make prediction
                predictions = model.predict(image_array, verbose=0)
                logger.debug(f"Raw predictions shape: {predictions.shape}")
                logger.debug(f"Raw predictions: {predictions}")
                
                # Flatten if needed (handle batch dimension)
                if predictions.ndim == 2:
                    predictions = predictions[0]
                
                logger.debug(f"Flattened predictions: {predictions}")
                
                # Validate output
                if predictions.size == 0:
                    logger.warning(f"  Method {method}: Invalid output shape {predictions.shape}")
                    continue
                
                # Use validation function to handle unexpected outputs
                class_idx, confidence = _validate_predictions(predictions.reshape(1, -1))
                
                # Check if prediction looks valid
                pred_variance = np.var(predictions) if predictions.size > 1 else 0
                pred_sum = np.sum(predictions)
                
                logger.debug(f"  Method {method}:")
                logger.debug(f"    Class: {class_idx}, Confidence: {confidence:.4f}")
                logger.debug(f"    Sum: {pred_sum:.4f}, Variance: {pred_variance:.6f}")
                
                # If this is the best prediction so far, save it
                if best_prediction is None or (confidence > best_prediction['confidence'] and (pred_variance > best_prediction.get('variance', -1) or pred_variance == 0)):
                    best_prediction = {
                        'method': method,
                        'class_idx': class_idx,
                        'confidence': confidence,
                        'variance': float(pred_variance),
                        'sum': float(pred_sum),
                        'all_predictions': {
                            APPLE_DISEASE_CLASSES.get(i, f"Class {i}"): float(predictions[i] if i < len(predictions) else 0)
                            for i in range(max(4, len(predictions)))  # Always show 4 classes
                        }
                    }
                    logger.debug(f"  ✅ Method {method} selected as best so far")
                
            except Exception as e:
                logger.warning(f"  Method {method} failed: {e}")
                import traceback
                logger.debug(traceback.format_exc())
                continue
        
        if best_prediction is None:
            logger.error("All preprocessing methods failed")
            return None
        
        # Get disease name
        raw_class_id = int(best_prediction['class_idx'])
        raw_disease_name = APPLE_DISEASE_CLASSES.get(
            raw_class_id,
            f"Unknown Disease (Class {raw_class_id})"
        )
        threshold = CONFIDENCE_THRESHOLD if confidence_threshold is None else confidence_threshold
        is_unknown = best_prediction['confidence'] < threshold
        disease_name = raw_disease_name if not is_unknown else "Unknown"

        logger.info(
            f"✅ Final prediction: {disease_name} "
            f"(raw: {raw_disease_name}, confidence: {best_prediction['confidence']:.2%}, method: {best_prediction['method']})"
        )
        
        return {
            "class_id": -1 if is_unknown else raw_class_id,
            "disease_name": disease_name,
            "confidence": best_prediction['confidence'],
            "raw_class_id": raw_class_id,
            "raw_class_name": raw_disease_name,
            "is_unknown": is_unknown,
            "all_predictions": best_prediction['all_predictions'],
            "preprocessing_method": best_prediction['method']
        }
    
    except Exception as e:
        logger.error(f"Error during disease prediction: {e}")
        import traceback
        logger.debug(traceback.format_exc())
        return None


def get_disease_info(disease_name: str) -> Dict:
    """
    Get disease information from DISEASE_INFO dictionary
    
    Args:
        disease_name: Name of the disease
    
    Returns:
        Dictionary with disease information
    """
    from utils import DISEASE_INFO
    
    # Try exact match
    if disease_name in DISEASE_INFO:
        return DISEASE_INFO[disease_name]
    
    # Try mapping
    disease_mapping = {
        "Apple Scab": "Apple Scab",
        "Black Rot": "Apple with Black Rot",
        "Cedar Apple Rust": "Cedar Apple Rust",
        "Healthy Apple": "Healthy Apple",
    }
    
    mapped_name = disease_mapping.get(disease_name)
    if mapped_name and mapped_name in DISEASE_INFO:
        return DISEASE_INFO[mapped_name]
    
    # Return generic info if not found
    return {
        "crop": "Olma",
        "disease": disease_name,
        "advice": "Mahsulotni kasallik xususiyatiga qarab ishlov bering.",
        "care_instructions": [],
        "watering_advice": "Tuproqni nam holda saqlang.",
        "development_stages": []
    }


def get_model_info() -> Dict:
    """Get information about the loaded model"""
    model = load_apple_model()
    return {
        "model_path": APPLE_MODEL_PATH,
        "model_loaded": model is not None,
        "classes": APPLE_DISEASE_CLASSES,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "input_shape": model.input_shape if model else None,
        "output_shape": model.output_shape if model else None,
    }
