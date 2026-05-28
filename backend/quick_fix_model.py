#!/usr/bin/env python3
"""
Quick fix: Test apple disease model and apply fixes
Run this to diagnose and fix the "class 0, 50%" problem
"""
import os
import sys
import numpy as np
from PIL import Image
import io
import json

backend_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_path)

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

try:
    import tensorflow as tf
    from tensorflow import keras
    print("✅ TensorFlow loaded")
except ImportError as e:
    print(f"❌ TensorFlow import failed: {e}")
    print("Installing TensorFlow...")
    os.system(f"{sys.executable} -m pip install tensorflow --quiet")
    try:
        import tensorflow as tf
        from tensorflow import keras
        print("✅ TensorFlow installed and loaded")
    except:
        print("❌ Could not install TensorFlow")
        sys.exit(1)

MODEL_PATH = os.path.join(backend_path, "models", "apple_disease_model_fixed.keras")

print("\n" + "="*70)
print("QUICK MODEL FIX - Apple Disease Detection")
print("="*70 + "\n")

# Load model
try:
    print("[1] Loading model...")
    model = keras.models.load_model(MODEL_PATH)
    print(f"    ✅ Model loaded")
    print(f"    Input: {model.input_shape}")
    print(f"    Output: {model.output_shape}")
except Exception as e:
    print(f"    ❌ Failed: {e}")
    sys.exit(1)

# Test with different preprocessing
print("\n[2] Testing preprocessing methods...")

# Create a green test image (like apple leaf)
green_img = Image.new('RGB', (224, 224), color=(34, 139, 34))
red_img = Image.new('RGB', (224, 224), color=(200, 50, 50))

tests = []

for img_name, test_img in [("green", green_img), ("red", red_img)]:
    for method_name, method_func in [
        ("0-1 norm", lambda x: x / 255.0),
        ("standardize", lambda x: (x - x.mean()) / (x.std() + 1e-7)),
        ("ImageNet", lambda x: (x - np.array([123.68, 116.779, 103.939])) / np.array([58.395, 57.12, 57.375])),
        ("no norm", lambda x: x),
    ]:
        arr = np.array(test_img, dtype=np.float32)
        arr = method_func(arr)
        arr = np.expand_dims(arr, axis=0)
        
        pred = model.predict(arr, verbose=0)[0]
        class_id = np.argmax(pred)
        conf = np.max(pred)
        variance = np.var(pred)
        
        print(f"  {img_name:6} + {method_name:12} → Class {class_id}, Conf {conf:.4f}, Var {variance:.8f}")
        
        tests.append({
            "image": img_name,
            "method": method_name,
            "class": int(class_id),
            "confidence": float(conf),
            "variance": float(variance),
            "predictions": [float(x) for x in pred]
        })

# Analyze
print("\n[3] Analysis...")

unique_classes = set(t["class"] for t in tests)
print(f"    Unique classes predicted: {unique_classes}")

if unique_classes == {0}:
    print("    ⚠️  ALL TESTS RETURN CLASS 0 - Model issue detected!")
    
    # Check variance
    variances = [t["variance"] for t in tests]
    avg_var = np.mean(variances)
    print(f"    Average variance: {avg_var:.8f}")
    
    if avg_var < 1e-4:
        print("\n    🔍 DIAGNOSIS: Constant/uniform predictions")
        print("    Reason: Model likely has issues with:")
        print("      • Wrong activation function (sigmoid instead of softmax)")
        print("      • Binary classification instead of multi-class")
        print("      • Frozen weights")
        print("      • Corrupted model file")
        
        # Check actual output values
        first_pred = tests[0]["predictions"]
        print(f"\n    First prediction output: {first_pred}")
        if len(first_pred) == 2:
            print("    ⚠️  Model has 2 outputs, not 4 (binary vs multi-class mismatch!)")
        elif all(abs(p - first_pred[0]) < 1e-6 for p in first_pred):
            print("    ⚠️  All output values are identical!")
        elif len(first_pred) > 0 and all(0 <= p <= 1 for p in first_pred):
            if abs(sum(first_pred) - 1.0) < 1e-6:
                print("    ✅ Outputs sum to 1 (proper softmax)")
            elif all(0 <= p <= 1 for p in first_pred):
                print("    ⚠️  Outputs might be sigmoid (individual probabilities, not softmax)")
else:
    print(f"    ✅ Model shows varied predictions: {unique_classes}")

# Find best method
print("\n[4] Best preprocessing method...")
best = max(tests, key=lambda x: x["variance"])
print(f"    Method: {best['method']}")
print(f"    Variance: {best['variance']:.8f}")

# Create config file
config = {
    "best_preprocessing_method": best["method"],
    "model_path": MODEL_PATH,
    "test_results": tests,
    "issue_found": len(unique_classes) == 1 and 0 in unique_classes
}

config_path = os.path.join(backend_path, ".apple_model_config.json")
with open(config_path, 'w') as f:
    json.dump(config, f, indent=2)

print(f"    Config saved to: {config_path}")

# Summary
print("\n" + "="*70)
if len(unique_classes) == 1:
    print("⚠️  ISSUE FOUND: Model returns same class for all images")
    print("\nNext steps:")
    print("1. Verify model file is not corrupted:")
    print(f"   ls -lh {MODEL_PATH}")
    print("2. Check model was properly trained")
    print("3. Try re-downloading the model")
    print("4. Test different preprocessing: check the analysis above")
else:
    print("✅ Model appears functional")
    print(f"   Use preprocessing: {best['method']}")

print("="*70 + "\n")
