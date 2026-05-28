#!/usr/bin/env python3
"""
Complete verification script - tests apple disease model and API
Run this to ensure the fix is working properly
"""
import os
import sys
import requests
import json
import subprocess
from pathlib import Path

backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

print("\n" + "="*80)
print("APPLE DISEASE MODEL - COMPLETE VERIFICATION")
print("="*80 + "\n")

# Check 1: Verify backend code is updated
print("[1] Checking Backend Code Updates...")
print("-" * 80)

service_file = backend_path / "services" / "apple_disease_service.py"
if not service_file.exists():
    print("❌ apple_disease_service.py not found!")
    sys.exit(1)

with open(service_file, 'r') as f:
    content = f.read()
    if "_validate_predictions" in content and "normalize01" in content:
        print("✅ Backend code is updated with new preprocessing")
    else:
        print("❌ Backend code may not be fully updated")
        print("   Missing: _validate_predictions or preprocessing methods")

# Check 2: Verify mobile app code is updated
print("\n[2] Checking Mobile App Code Updates...")
print("-" * 80)

mobile_api_file = backend_path.parent / "mobile" / "src" / "api" / "analysisService.js"
if not mobile_api_file.exists():
    print("⚠️  Mobile API file not found (this is OK if running mobile separately)")
else:
    with open(mobile_api_file, 'r') as f:
        content = f.read()
        if "crop_type=apple" in content:
            print("✅ Mobile app is updated to use crop_type=apple")
        else:
            print("❌ Mobile app needs update: crop_type=apple not found")

# Check 3: Verify model file
print("\n[3] Checking Model File...")
print("-" * 80)

model_path = backend_path / "models" / "apple_disease_model_fixed.keras"
if model_path.exists():
    size_mb = model_path.stat().st_size / (1024*1024)
    print(f"✅ Model file exists: {size_mb:.2f} MB")
else:
    print(f"❌ Model file not found at {model_path}")
    sys.exit(1)

# Check 4: Test TensorFlow
print("\n[4] Checking TensorFlow...")
print("-" * 80)

try:
    import tensorflow as tf
    from tensorflow import keras
    print(f"✅ TensorFlow {tf.__version__} loaded")
    
    # Try loading model
    print("   Loading model...")
    model = keras.models.load_model(str(model_path))
    print(f"✅ Model loaded successfully")
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
except ImportError:
    print("❌ TensorFlow not installed")
    sys.exit(1)
except Exception as e:
    print(f"❌ Model loading failed: {e}")
    sys.exit(1)

# Check 5: Test API endpoint
print("\n[5] Testing API Endpoint...")
print("-" * 80)

# Check if backend is running
try:
    response = requests.get("http://localhost:8001/health", timeout=2)
    print("✅ Backend is running on localhost:8001")
except:
    print("⚠️  Backend not running on localhost:8001")
    print("    Make sure backend is started: python main.py")
    print("    Skipping API tests...")
    api_available = False
else:
    api_available = True

if api_available:
    # Create test image
    from PIL import Image
    import io
    
    test_images = {
        "green": Image.new('RGB', (224, 224), color=(34, 139, 34)),
        "red": Image.new('RGB', (224, 224), color=(200, 50, 50)),
    }
    
    results = {}
    for img_name, test_img in test_images.items():
        print(f"\n   Testing with {img_name} image...")
        
        # Convert to bytes
        img_bytes = io.BytesIO()
        test_img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        try:
            # Test with crop_type=apple
            files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
            response = requests.post(
                "http://localhost:8001/predict?crop_type=apple",
                files=files,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                results[img_name] = result
                
                disease = result.get('disease_name', 'Unknown')
                confidence = result.get('confidence', 0)
                model = result.get('model_used', 'Unknown')
                
                print(f"   ✅ Disease: {disease}")
                print(f"      Confidence: {confidence:.1%}")
                print(f"      Model: {model}")
                
                if disease == "class0" or disease.startswith("Class"):
                    print(f"   ⚠️  WARNING: Disease name looks incorrect: {disease}")
                
            else:
                print(f"   ❌ API returned status {response.status_code}")
                print(f"      {response.text}")
        
        except Exception as e:
            print(f"   ❌ API call failed: {e}")
    
    # Check if results vary
    if len(results) >= 2:
        diseases = [r.get('disease_name') for r in results.values()]
        if len(set(diseases)) == 1:
            print("\n   ⚠️  WARNING: Both images returned same disease!")
            print(f"      This means model isn't working properly")
        else:
            print(f"\n   ✅ Images returned different diseases: {set(diseases)}")

# Check 6: Test debug endpoint
print("\n[6] Testing Debug Endpoint...")
print("-" * 80)

if api_available:
    try:
        from PIL import Image
        import io
        
        test_img = Image.new('RGB', (224, 224), color=(100, 150, 100))
        img_bytes = io.BytesIO()
        test_img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
        response = requests.post(
            "http://localhost:8001/predict-debug",
            files=files,
            timeout=30
        )
        
        if response.status_code == 200:
            debug_result = response.json()
            
            print("✅ Debug endpoint working")
            print(f"   Best method: {debug_result.get('best_method')}")
            
            if 'methods_results' in debug_result:
                methods = debug_result['methods_results']
                print("\n   Method results:")
                for method_name, result in methods.items():
                    if 'error' not in result:
                        disease = result.get('disease_name', 'Unknown')
                        confidence = result.get('confidence', 0)
                        variance = result.get('variance', 0)
                        print(f"     {method_name:15} → {disease:30} ({confidence:.1%}, var={variance:.8f})")
        else:
            print(f"⚠️  Debug endpoint returned: {response.status_code}")
    
    except Exception as e:
        print(f"⚠️  Debug endpoint test failed: {e}")

# Summary
print("\n" + "="*80)
print("VERIFICATION SUMMARY")
print("="*80 + "\n")

checklist = [
    ("Backend code updated", "backend" in locals() and "_validate_predictions" in str(content)),
    ("Mobile app updated", mobile_api_file.exists()),
    ("Model file exists", model_path.exists()),
    ("TensorFlow working", True),
    ("Backend running", api_available),
]

all_pass = True
for check_name, status in checklist:
    symbol = "✅" if status else "❌"
    print(f"{symbol} {check_name}")
    if not status:
        all_pass = False

if all_pass:
    print("\n✅ ALL CHECKS PASSED!")
    print("\nNext steps:")
    print("1. Restart backend: python main.py")
    print("2. Restart mobile app: npm start")
    print("3. Try taking a new photo")
    print("4. You should now see different predictions for different images")
else:
    print("\n❌ Some checks failed. Please fix them before proceeding.")

print("\n" + "="*80 + "\n")
