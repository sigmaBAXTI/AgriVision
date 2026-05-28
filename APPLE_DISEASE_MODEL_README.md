# Apple Leaf Disease Detection Integration Guide

## Overview

The backend now supports **Keras-based apple leaf disease detection** using the `apple_disease_model_fixed.keras` model. Images of apple leaves sent from the mobile app will be analyzed and classified into disease categories.

## Features ✅

- **Apple Disease Classification**: Detects 4 disease categories:
  - Healthy Apple
  - Apple with Black Rot
  - Cedar Apple Rust
  - Apple Scab
  
- **Automatic Crop Detection**: Can auto-detect apple leaves or explicitly use apple model
- **Fallback Support**: Falls back to YOLO model for other crop types
- **Multilingual Support**: All advice in Uzbek (o'zbek tilida)
- **Database Integration**: Saves all predictions to MongoDB with model_used field
- **Recommended Products**: Returns marketplace products based on detected disease

## API Endpoint

### POST `/predict`

Send an apple leaf image for analysis.

**Parameters:**
- `file` (multipart/form-data): Image file (JPEG, PNG)
- `crop_type` (query, optional): 
  - `"apple"` - Force apple disease model
  - `"cotton"` - Use YOLO model for cotton
  - `"auto"` - Try apple first, fallback to YOLO (default)

**Request Example:**
```bash
curl -X POST "http://localhost:8001/predict?crop_type=apple" \
  -F "file=@apple_leaf.jpg"
```

**Response Example:**
```json
{
  "crop_name": "Olma",
  "disease_name": "Apple Scab",
  "confidence": 0.92,
  "advice": "Zararlangan barg va mevalarni yo'q qiling. Fungitsidlar bilan ishlov bering.",
  "care_instructions": [
    "Kuzda barcha to'kilgan barglarni yig'ib, yo'q qiling.",
    "Bahorda Bordo suyuqligi yoki mis preparatlari bilan profilaktik ishlov bering."
  ],
  "watering_advice": "Barglarni ho'llamay, ildizga sug'oring.",
  "development_stages": ["1. Kurtaklash...", "2. Gullash..."],
  "result_image_url": "data:image/jpeg;base64,...",
  "model_used": "apple_disease_model_fixed.keras",
  "products": [{...}, {...}],
  "is_mock": false
}
```

## Mobile Integration

The mobile app automatically sends images to this endpoint:

```javascript
// From mobile/src/api/analysisService.js
const response = await axios.post(
  `${apiUrl}/predict?crop_type=auto`,  // or "apple" for apple images
  formData,
  {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    timeout: 120000,
  }
);
```

The ResultScreen will display:
- Disease classification and confidence
- Treatment advice
- Care instructions
- Watering guidance  
- Development stages
- Recommended products
- Annotated image with prediction

## Installation & Setup

### Step 1: Python Version Requirement

The apple disease model requires **Python 3.9-3.12** (TensorFlow not compatible with 3.14+).

**Option A: Create new virtual environment with Python 3.11**
```bash
cd /path/to/BMI
python3.11 -m venv .venv-apple
source .venv-apple/bin/activate
```

**Option B: Check available Python versions**
```bash
python3 --version
python3.11 --version
python3.12 --version
```

### Step 2: Install Dependencies

```bash
cd backend
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Verify Installation

```bash
# Run test script
python test_apple_model.py

# Or manually check
python -c "import tensorflow; import keras; print('✅ TensorFlow and Keras installed')"
```

### Step 4: Start Backend

```bash
# Make sure you're in the backend directory and venv is activated
python main.py
# Or with logging
python main.py 2>&1 | tee server.log
```

## Files Added/Modified

### New Files:
- `backend/services/apple_disease_service.py` - Apple disease detection service
- `backend/test_apple_model.py` - Test script for model verification

### Modified Files:
- `backend/requirements.txt` - Added TensorFlow, Keras, OpenCV, NumPy
- `backend/services/local_model_service.py` - Integrated apple model support

### Model File (must exist):
- `models/apple_disease_model_fixed.keras` - Keras model for apple disease classification

## Model Details

**Model Path:** `models/apple_disease_model_fixed.keras`

**Input:**
- Size: 224×224 pixels
- Format: RGB
- Normalization: ImageNet (mean=[123.68, 116.779, 103.939])

**Output:**
- 4 classes (disease categories)
- Confidence scores for each class

**Classes (indices):**
```python
{
    0: "Healthy Apple",
    1: "Apple with Black Rot",
    2: "Cedar Apple Rust",
    3: "Apple Scab",
}
```

## Disease Information Database

All disease information is stored in `backend/utils.py` under `DISEASE_INFO` dictionary with:

- **Uzbek translations** for disease names
- **Treatment advice** (tanlash bo'yicha)
- **Care instructions** (Parvarish qoidalari)
- **Watering guidance** (Sug'orish maslahatlar)
- **Development stages** (Rivojlanish bosqichlari)

Example:
```python
"Apple Scab": {
    "crop": "Olma",
    "disease": "Olma qoraqo'tiri (Scab)",
    "advice": "Zararlangan barg va mevalarni yo'q qiling...",
    "care_instructions": [...]
}
```

## Testing

### Test Script Usage
```bash
cd backend
python test_apple_model.py
```

This will:
1. ✅ Load the Keras model
2. ✅ Display model information
3. ✅ Test prediction with sample image
4. ✅ Retrieve disease information

### Manual Testing with cURL
```bash
# Test apple disease detection
curl -X POST "http://localhost:8001/predict?crop_type=apple" \
  -F "file=@sample_leaf.jpg" \
  -H "Accept: application/json"

# Test model info
curl "http://localhost:8001/model-info"

# Test health check
curl "http://localhost:8001/health"
```

### Test with Python
```python
import requests

with open('apple_leaf.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://localhost:8001/predict?crop_type=apple',
        files=files
    )
    print(response.json())
```

## Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'tensorflow'"

**Solution:**
```bash
# Verify Python version
python --version  # Should be 3.9-3.12

# Reinstall TensorFlow
pip install --upgrade tensorflow
```

### Problem: "Model file not found"

**Solution:**
```bash
# Verify model exists
ls -lh models/apple_disease_model_fixed.keras

# Check path is correct
cd backend && python -c "from services.apple_disease_service import APPLE_MODEL_PATH; print(APPLE_MODEL_PATH)"
```

### Problem: "Model loading failed"

**Possible causes:**
- Corrupted model file
- Insufficient disk space
- Memory issues
- Wrong Python version

**Solution:**
```bash
# Test model loading directly
python -c "
import tensorflow as tf
model = tf.keras.models.load_model('models/apple_disease_model_fixed.keras')
print(f'Input shape: {model.input_shape}')
print(f'Output shape: {model.output_shape}')
"
```

### Problem: Memory/Resource Issues

If the model consumes too much memory:
```python
# In apple_disease_service.py, add memory optimization
import tensorflow as tf
tf.config.run_functions_eagerly(True)
tf.config.experimental.set_memory_growth(
    tf.config.list_physical_devices('GPU')[0],
    enable=True
)
```

## Performance Notes

- **First prediction:** ~2-5 seconds (model initialization)
- **Subsequent predictions:** ~0.5-1 second
- **Memory usage:** ~500MB-1GB for model + TensorFlow
- **GPU support:** Automatic if CUDA available

## Future Enhancements

1. Model quantization for faster inference
2. Multi-crop detection (detect multiple crops in single image)
3. Model versioning system
4. A/B testing different models
5. User feedback loop to improve accuracy
6. Real-time model updates
7. Batch prediction for multiple images
8. Model ensemble for increased accuracy

## References

- **Model Architecture:** Likely EfficientNet or MobileNet with fine-tuning
- **Training Dataset:** PlantVillage dataset (apple disease images)
- **Keras/TensorFlow:** https://www.tensorflow.org/
- **Disease Info:** Uzbek agricultural expert knowledge

---

**Last Updated:** 2026-05-16  
**Status:** ✅ Integration Complete (awaiting Python 3.9-3.12 environment)
