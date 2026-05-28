"""
Diagnostic script to identify the issue with apple disease model
Tests model loading, structure, and predictions
"""
import os
import sys
import numpy as np
from PIL import Image
import io

backend_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_path)

import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Test TensorFlow
try:
    import tensorflow as tf
    from tensorflow import keras
    print(f"✅ TensorFlow version: {tf.__version__}")
    print(f"✅ Keras version: {keras.__version__}")
except Exception as e:
    print(f"❌ TensorFlow error: {e}")
    sys.exit(1)

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "apple_disease_model_fixed.keras")

print("\n" + "="*70)
print("APPLE DISEASE MODEL DIAGNOSTIC")
print("="*70)

# 1. Check model file
print("\n[1] MODEL FILE CHECK")
print(f"    Path: {MODEL_PATH}")
print(f"    Exists: {os.path.exists(MODEL_PATH)}")
if os.path.exists(MODEL_PATH):
    size = os.path.getsize(MODEL_PATH) / (1024*1024)  # Size in MB
    print(f"    Size: {size:.2f} MB")

# 2. Load model
print("\n[2] MODEL LOADING")
try:
    model = keras.models.load_model(MODEL_PATH)
    print("    ✅ Model loaded successfully")
except Exception as e:
    print(f"    ❌ Model loading failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 3. Inspect model structure
print("\n[3] MODEL STRUCTURE")
print(f"    Input shape: {model.input_shape}")
print(f"    Output shape: {model.output_shape}")
print(f"    Input dtype: {model.inputs[0].dtype}")
print(f"    Output dtype: {model.outputs[0].dtype}")

# 4. Get model details
print("\n[4] MODEL DETAILS")
print(f"    Total layers: {len(model.layers)}")
print(f"    Total parameters: {model.count_params():,}")

# Print first few layers
print("\n    First 5 layers:")
for i, layer in enumerate(model.layers[:5]):
    print(f"      {i}: {layer.name} - {type(layer).__name__}")

# Print last few layers
print("\n    Last 5 layers:")
for i, layer in enumerate(model.layers[-5:], start=len(model.layers)-5):
    print(f"      {i}: {layer.name} - {type(layer).__name__}")

# 5. Test with random input
print("\n[5] TEST WITH RANDOM INPUT")
random_input = np.random.randn(1, *model.input_shape[1:]).astype(np.float32)
try:
    predictions = model.predict(random_input, verbose=0)
    print(f"    ✅ Prediction successful")
    print(f"    Output shape: {predictions.shape}")
    print(f"    Output values: {predictions[0]}")
    print(f"    Max value: {np.max(predictions):.6f}")
    print(f"    Min value: {np.min(predictions):.6f}")
    print(f"    Sum: {np.sum(predictions[0]):.6f}")
except Exception as e:
    print(f"    ❌ Prediction failed: {e}")
    import traceback
    traceback.print_exc()

# 6. Test with a real image
print("\n[6] TEST WITH REAL IMAGE")
sample_image_path = os.path.join(os.path.dirname(__file__), "sample_leaf.jpg")

if not os.path.exists(sample_image_path):
    print(f"    Creating test image at {sample_image_path}...")
    test_img = Image.new('RGB', (224, 224), color=(34, 139, 34))
    test_img.save(sample_image_path)
    print(f"    ✅ Test image created")
else:
    print(f"    ✅ Sample image found: {sample_image_path}")

try:
    with open(sample_image_path, 'rb') as f:
        image_bytes = f.read()
    
    # Load image
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    print(f"    Image size: {image.size}")
    
    # Preprocess (try multiple methods)
    print("\n    Testing preprocessing methods:")
    
    # Method 1: ImageNet normalization (current)
    img1 = image.resize((224, 224), Image.Resampling.LANCZOS)
    img1_array = np.array(img1, dtype=np.float32)
    img1_norm = (img1_array - np.array([123.68, 116.779, 103.939])) / np.array([1.0, 1.0, 1.0])
    img1_norm = np.expand_dims(img1_norm, axis=0)
    
    # Method 2: 0-1 normalization
    img2 = image.resize((224, 224), Image.Resampling.LANCZOS)
    img2_array = np.array(img2, dtype=np.float32) / 255.0
    img2_norm = np.expand_dims(img2_array, axis=0)
    
    # Method 3: No normalization
    img3 = image.resize((224, 224), Image.Resampling.LANCZOS)
    img3_array = np.array(img3, dtype=np.float32)
    img3_norm = np.expand_dims(img3_array, axis=0)
    
    # Method 4: Standardization (mean=0, std=1)
    img4 = image.resize((224, 224), Image.Resampling.LANCZOS)
    img4_array = np.array(img4, dtype=np.float32)
    img4_norm = (img4_array - img4_array.mean()) / (img4_array.std() + 1e-7)
    img4_norm = np.expand_dims(img4_norm, axis=0)
    
    print("\n    Prediction with Method 1 (ImageNet norm):")
    pred1 = model.predict(img1_norm, verbose=0)
    print(f"      Output: {pred1[0]}")
    print(f"      ArgMax: {np.argmax(pred1[0])}, Confidence: {np.max(pred1[0]):.4f}")
    
    print("\n    Prediction with Method 2 (0-1 norm):")
    pred2 = model.predict(img2_norm, verbose=0)
    print(f"      Output: {pred2[0]}")
    print(f"      ArgMax: {np.argmax(pred2[0])}, Confidence: {np.max(pred2[0]):.4f}")
    
    print("\n    Prediction with Method 3 (No norm):")
    pred3 = model.predict(img3_norm, verbose=0)
    print(f"      Output: {pred3[0]}")
    print(f"      ArgMax: {np.argmax(pred3[0])}, Confidence: {np.max(pred3[0]):.4f}")
    
    print("\n    Prediction with Method 4 (Standardization):")
    pred4 = model.predict(img4_norm, verbose=0)
    print(f"      Output: {pred4[0]}")
    print(f"      ArgMax: {np.argmax(pred4[0])}, Confidence: {np.max(pred4[0]):.4f}")
    
except Exception as e:
    print(f"    ❌ Image test failed: {e}")
    import traceback
    traceback.print_exc()

# 7. Check for model issues
print("\n[7] MODEL ISSUES CHECK")
print("    Testing if model output is uniform...")

# Test multiple times with different inputs
outputs = []
for i in range(5):
    rand_input = np.random.randn(1, *model.input_shape[1:]).astype(np.float32)
    pred = model.predict(rand_input, verbose=0)[0]
    outputs.append(pred)
    print(f"      Test {i+1}: {pred} (max={np.max(pred):.4f})")

# Check if all outputs are similar
variance = np.var(outputs, axis=0)
print(f"\n    Variance per class: {variance}")
if np.all(variance < 1e-6):
    print("    ⚠️  WARNING: Model outputs are uniform (identical for all inputs)!")
    print("    This suggests the model might be:")
    print("       - Not trained properly")
    print("       - Frozen/locked")
    print("       - A default/placeholder model")

print("\n" + "="*70)
print("DIAGNOSTIC COMPLETE")
print("="*70)
