"""
Complete model inspection and fix script
Identifies the issue with the apple disease model and provides solutions
"""
import os
import sys
import numpy as np
from PIL import Image
import io
import json

backend_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_path)

import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

print("\n" + "="*80)
print("APPLE DISEASE MODEL - COMPREHENSIVE DIAGNOSTIC & FIX")
print("="*80 + "\n")

# 1. Check TensorFlow
print("[STEP 1] TensorFlow/Keras Check")
print("-" * 80)
try:
    import tensorflow as tf
    from tensorflow import keras
    logger.info(f"✅ TensorFlow {tf.__version__} available")
    logger.info(f"✅ Keras {keras.__version__} available")
except ImportError as e:
    logger.error(f"❌ TensorFlow not available: {e}")
    sys.exit(1)

# 2. Check model file
MODEL_PATH = os.path.join(backend_path, "models", "apple_disease_model_fixed.keras")
print("\n[STEP 2] Model File Check")
print("-" * 80)
logger.info(f"Model path: {MODEL_PATH}")
if os.path.exists(MODEL_PATH):
    size_mb = os.path.getsize(MODEL_PATH) / (1024*1024)
    logger.info(f"✅ Model file exists ({size_mb:.2f} MB)")
else:
    logger.error(f"❌ Model file not found")
    sys.exit(1)

# 3. Load and inspect model
print("\n[STEP 3] Model Loading & Inspection")
print("-" * 80)
try:
    model = keras.models.load_model(MODEL_PATH)
    logger.info("✅ Model loaded successfully")
except Exception as e:
    logger.error(f"❌ Model loading failed: {e}")
    sys.exit(1)

# Print model structure
logger.info(f"\nModel Structure:")
logger.info(f"  Input shape: {model.input_shape}")
logger.info(f"  Output shape: {model.output_shape}")
logger.info(f"  Total layers: {len(model.layers)}")
logger.info(f"  Total parameters: {model.count_params():,}")

# Get the output layer
output_layer = model.layers[-1]
logger.info(f"\nOutput Layer:")
logger.info(f"  Name: {output_layer.name}")
logger.info(f"  Type: {type(output_layer).__name__}")

# Check activation function
if hasattr(output_layer, 'activation'):
    logger.info(f"  Activation: {output_layer.activation.__name__ if output_layer.activation else 'None'}")
if hasattr(output_layer, 'units'):
    logger.info(f"  Units: {output_layer.units}")

# 4. Test with random input
print("\n[STEP 4] Random Input Test")
print("-" * 80)
test_outputs = []
for i in range(3):
    random_input = np.random.randn(1, *model.input_shape[1:]).astype(np.float32)
    pred = model.predict(random_input, verbose=0)[0]
    test_outputs.append(pred)
    logger.info(f"Test {i+1}: {pred}")
    logger.info(f"  Sum: {np.sum(pred):.4f}, Variance: {np.var(pred):.6f}, Max: {np.max(pred):.4f}")

# Check if outputs are identical
variance_between_tests = np.var(test_outputs, axis=0)
logger.info(f"\nVariance between tests: {variance_between_tests}")
if np.all(variance_between_tests < 1e-8):
    logger.warning("⚠️  WARNING: Model outputs are identical for all inputs!")
    logger.warning("    This suggests:")
    logger.warning("    - Model is not properly trained")
    logger.warning("    - Model weights are frozen")
    logger.warning("    - Model returns default/placeholder values")

# 5. Create test image and test with it
print("\n[STEP 5] Real Image Test")
print("-" * 80)

# Create multiple test images
test_images = {
    "green_image": Image.new('RGB', (224, 224), color=(34, 139, 34)),
    "red_image": Image.new('RGB', (224, 224), color=(200, 50, 50)),
    "white_image": Image.new('RGB', (224, 224), color=(255, 255, 255)),
    "black_image": Image.new('RGB', (224, 224), color=(0, 0, 0)),
}

print("Testing with different preprocessing methods:\n")

results_summary = {
    "preprocessing_methods": ["normalize01", "standardize", "imagenet", "raw"],
    "test_images": {},
    "best_method": None,
    "issue_diagnosis": None
}

for img_name, test_img in test_images.items():
    logger.info(f"\n{img_name}:")
    img_results = {}
    
    for method in ["normalize01", "standardize", "imagenet", "raw"]:
        try:
            # Preprocess
            img_array = np.array(test_img, dtype=np.float32)
            
            if method == "normalize01":
                img_array = img_array / 255.0
            elif method == "standardize":
                img_array = (img_array - img_array.mean()) / (img_array.std() + 1e-7)
            elif method == "imagenet":
                mean = np.array([123.68, 116.779, 103.939])
                std = np.array([58.395, 57.12, 57.375])
                img_array = (img_array - mean) / std
            # raw: no processing
            
            img_array = np.expand_dims(img_array, axis=0)
            
            # Predict
            pred = model.predict(img_array, verbose=0)[0]
            class_idx = np.argmax(pred)
            confidence = np.max(pred)
            variance = np.var(pred)
            
            img_results[method] = {
                "class": int(class_idx),
                "confidence": float(confidence),
                "variance": float(variance),
                "sum": float(np.sum(pred))
            }
            
            logger.info(f"  {method:15} → Class {class_idx}, Conf: {confidence:.4f}, Var: {variance:.8f}")
            
        except Exception as e:
            logger.error(f"  {method:15} → ERROR: {e}")
            img_results[method] = {"error": str(e)}
    
    results_summary["test_images"][img_name] = img_results

# Analyze results
print("\n[STEP 6] Analysis & Diagnosis")
print("-" * 80)

# Check if any method gives different predictions
all_predictions_set = set()
for img_name, img_results in results_summary["test_images"].items():
    for method, result in img_results.items():
        if "error" not in result:
            all_predictions_set.add(result["class"])

logger.info(f"\nUnique class predictions across all tests: {all_predictions_set}")
if len(all_predictions_set) == 1:
    logger.warning("⚠️  Model always predicts the same class!")
elif len(all_predictions_set) <= 2:
    logger.warning("⚠️  Model has very limited prediction diversity!")
else:
    logger.info("✅ Model shows reasonable prediction diversity")

# Check variance patterns
variances = []
for img_name, img_results in results_summary["test_images"].items():
    for method, result in img_results.items():
        if "variance" in result:
            variances.append(result["variance"])

avg_variance = np.mean(variances)
logger.info(f"\nAverage prediction variance: {avg_variance:.8f}")
if avg_variance < 1e-4:
    results_summary["issue_diagnosis"] = "Model outputs are extremely uniform (likely untrained or corrupted)"
elif avg_variance < 1e-2:
    results_summary["issue_diagnosis"] = "Model outputs show very low confidence variation"
else:
    results_summary["issue_diagnosis"] = "Model outputs appear normal"

# Find best preprocessing method
best_method = None
best_variance = -1
for method in ["normalize01", "standardize", "imagenet", "raw"]:
    method_variances = []
    for img_name, img_results in results_summary["test_images"].items():
        if method in img_results and "variance" in img_results[method]:
            method_variances.append(img_results[method]["variance"])
    
    if method_variances:
        avg = np.mean(method_variances)
        if avg > best_variance:
            best_variance = avg
            best_method = method

if best_method:
    results_summary["best_method"] = best_method
    logger.info(f"\n✅ Recommended preprocessing: {best_method}")
    logger.info(f"   (Highest variance: {best_variance:.8f})")

# 7. Recommendations
print("\n[STEP 7] Recommendations & Solutions")
print("-" * 80)

if "class0, 50%" in results_summary["issue_diagnosis"] or avg_variance < 1e-4:
    logger.warning("\n🔧 ISSUE DETECTED: Constant predictions (class 0, 50%)")
    logger.warning("\nPossible causes:")
    logger.warning("1. Model file is corrupted or incomplete")
    logger.warning("2. Model was not trained properly (random/default weights)")
    logger.warning("3. Model output layer is misconfigured (sigmoid instead of softmax)")
    logger.warning("4. Model weights are frozen")
    
    logger.info("\nSolutions to try:")
    logger.info("1. Re-download the model file from source")
    logger.info("2. Verify model training was completed")
    logger.info("3. Check if model output layer uses softmax activation")
    logger.info("4. Try loading with: keras.models.load_model(..., compile=False)")
    logger.info("5. Inspect the model config for issues")
    
elif len(all_predictions_set) == 1:
    logger.warning("\n🔧 ISSUE DETECTED: Always same prediction")
    logger.warning("\nPossible causes:")
    logger.warning("1. Preprocessing method is wrong")
    logger.warning("2. Model is overfitting to one class")
    logger.warning("3. Training data was biased")
    
    logger.info(f"\nSolution: Try preprocessing method '{best_method}'")

else:
    logger.info("\n✅ Model appears to be working correctly!")
    logger.info(f"   Use preprocessing method: {best_method}")

# 8. Save diagnostic report
print("\n[STEP 8] Saving Diagnostic Report")
print("-" * 80)

report_path = os.path.join(backend_path, "model_diagnostic_report.json")
with open(report_path, 'w') as f:
    json.dump(results_summary, f, indent=2)
logger.info(f"✅ Report saved to: {report_path}")

print("\n" + "="*80)
print("DIAGNOSTIC COMPLETE")
print("="*80 + "\n")

# Save recommended settings
print("[STEP 9] Updating Service Configuration")
print("-" * 80)

if best_method and best_method != "normalize01":
    logger.info(f"\n✅ Recommended preprocessing method: {best_method}")
    logger.info("   Update apple_disease_service.py to use this method")
    logger.info(f"   In preprocess_image() calls, use: method='{best_method}'")

print("\nDone!")
