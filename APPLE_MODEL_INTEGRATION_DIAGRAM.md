# Complete Apple Leaf Disease Detection Pipeline

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      MOBILE APP (React Native)                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ CameraScreen.js                                          │  │
│  │ ├─ takePicture() → Capture from camera                   │  │
│  │ └─ pickFromGallery() → Select from gallery               │  │
│  └─────────────────────────┬────────────────────────────────┘  │
│                            │                                    │
│                    imageUri: file:///path                      │
│                            │                                    │
│  ┌─────────────────────────▼────────────────────────────────┐  │
│  │ ResultScreen.js                                          │  │
│  │ ├─ performAnalysis()                                     │  │
│  │ └─ analyzeImage(imageUri)                                │  │
│  └─────────────────────────┬────────────────────────────────┘  │
│                            │                                    │
└────────────────────────────┼────────────────────────────────────┘
                             │
                    ┌────────▼──────────┐
                    │ FormData {file}   │
                    │ POST /predict     │
                    └────────┬──────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          │      BACKEND (FastAPI)              │
          │                  │                  │
     ┌────▼──────────────────┼──────────────────────┐
     │ main.py                                      │
     │ ├─ CORS enabled                              │
     │ ├─ MongoDB integration                       │
     │ ├─ Static file server                        │
     │ └─ Service routing                           │
     └────────────┬──────────────────────────────────┘
                  │
     ┌────────────▼──────────────────────────────────┐
     │ local_model_service.py                        │
     │                                               │
     │ POST /predict                                │
     │   ├─ Read image from upload                  │
     │   ├─ Check crop_type parameter              │
     │   │                                           │
     │   ├─ IF apple mode:                          │
     │   │  └─ Call apple_disease_service           │
     │   │     ├─ load_apple_model()                │
     │   │     ├─ preprocess_image()                │
     │   │     ├─ model.predict()                   │
     │   │     └─ Get disease info                  │
     │   │                                           │
     │   ├─ ELSE (cotton/fallback):                 │
     │   │  └─ Use YOLO model                       │
     │   │                                           │
     │   ├─ Create annotated image                  │
     │   ├─ Get product recommendations             │
     │   ├─ Save to MongoDB                         │
     │   └─ Return JSON response                    │
     │                                               │
     └──────────────────────────────────────────────┘
                     │
     ┌───────────────┼──────────────────────────────┐
     │               │                              │
     │         ┌─────▼──────┐            ┌─────────▼──┐
     │         │ AppleDisease           │ YOLO       │
     │         │ Service                │ Model      │
     │         │                        │            │
     │         │ ┌─────────────────┐   │ ┌────────┐ │
     │         │ │ Keras Model     │   │ │.pt file│ │
     │         │ │ (apple_disease_ │   │ │        │ │
     │         │ │  model_fixed    │   │ └────────┘ │
     │         │ │  .keras)        │   └────────────┘
     │         │ │                 │
     │         │ │ Input: 224x224  │
     │         │ │ Output: 4 classes
     │         │ └─────────────────┘
     │         │
     │         │ Classes:
     │         │ 0: Healthy Apple
     │         │ 1: Black Rot
     │         │ 2: Cedar Rust
     │         │ 3: Apple Scab
     │         │
     │         └─────────────────────┘
     │
     │   ┌─────────────────────────────────────┐
     │   │ utils.py - DISEASE_INFO Dict        │
     │   │ ├─ Olma (Apple) details             │
     │   │ ├─ Gilos (Cherry)                   │
     │   │ ├─ Makkajo'xori (Corn)              │
     │   │ └─ Other crop diseases              │
     │   └─────────────────────────────────────┘
     │
     │   ┌─────────────────────────────────────┐
     │   │ database_mongo.py                   │
     │   │ ├─ scan_history collection          │
     │   │ ├─ products collection              │
     │   │ └─ get_recommended_products()       │
     │   └─────────────────────────────────────┘
     │
     └──────────────────────────────────────────────┘
                     │
          ┌──────────▼──────────┐
          │ JSON Response       │
          │ {                   │
          │   crop_name,        │
          │   disease_name,     │
          │   confidence,       │
          │   advice,           │
          │   products,         │
          │   result_image_url, │
          │   model_used        │
          │ }                   │
          └──────────┬──────────┘
                     │
          ┌──────────▼──────────────────────────┐
          │ ResultScreen.js                     │
          │ ├─ Display prediction               │
          │ ├─ Show disease info                │
          │ ├─ Show advice & instructions       │
          │ ├─ Show recommended products        │
          │ ├─ Display annotated image          │
          │ └─ Save to history                  │
          └─────────────────────────────────────┘
```

## Data Flow: Apple Leaf Image → Diagnosis

```
Apple Leaf Image (JPG/PNG)
    │
    ├─→ Load into PIL Image object
    │
    ├─→ Resize to 224×224
    │
    ├─→ Convert to RGB array
    │
    ├─→ Normalize (ImageNet: subtract mean, divide by std)
    │
    ├─→ Add batch dimension [1, 224, 224, 3]
    │
    ├─→ Keras Model Inference
    │   ├─ Input: [1, 224, 224, 3] normalized array
    │   ├─ Process through layers
    │   └─ Output: [1, 4] confidence scores
    │
    ├─→ Get argmax → Class ID (0-3)
    │   ├─ 0: "Healthy Apple"
    │   ├─ 1: "Apple with Black Rot"
    │   ├─ 2: "Cedar Apple Rust"
    │   └─ 3: "Apple Scab"
    │
    ├─→ Get confidence score (0.0-1.0)
    │
    ├─→ Map to DISEASE_INFO dictionary
    │   ├─ Get Uzbek disease name
    │   ├─ Get treatment advice
    │   ├─ Get care instructions
    │   ├─ Get watering advice
    │   └─ Get development stages
    │
    ├─→ Create annotated image
    │   └─ Add label with disease + confidence
    │
    ├─→ Convert to base64 data URL
    │
    ├─→ Get recommended products from MongoDB
    │
    ├─→ Format response
    │
    └─→ Return to mobile app
```

## Request/Response Flow

### Request (Mobile → Backend)

```
POST /predict?crop_type=apple
Content-Type: multipart/form-data

Body:
{
  "file": <binary image data>
}
```

### Response (Backend → Mobile)

```json
{
  "crop_name": "Olma",
  "disease_name": "Apple Scab",
  "confidence": 0.9234,
  "advice": "Zararlangan barg va mevalarni yo'q qiling. Fungitsidlar bilan ishlov bering.",
  "care_instructions": [
    "Kuzda barcha to'kilgan barglarni yig'ib, yo'q qiling.",
    "Bahorda Bordo suyuqligi yoki mis preparatlari bilan profilaktik ishlov bering.",
    "Daraxtlarni kesish orqali havo aylanishini yaxshilang.",
    "Kasallikka chidamli navlarni tanlang."
  ],
  "watering_advice": "Barglarni ho'llamay, ildizga sug'oring. Tomchi sug'orish tavsiya etiladi.",
  "development_stages": [
    "1. Kurtaklash (mart-aprel): Profilaktik fungitsid purkang.",
    "2. Gullash (aprel-may): Suv bilan purkalishdan saqlaning.",
    "3. Meva tugish (may-iyun): Zararlangan mevalarni olib tashlang.",
    "4. Pishish (iyul-sentyabr): Hosilni o'z vaqtida terib oling."
  ],
  "result_image_url": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
  "model_used": "apple_disease_model_fixed.keras",
  "products": [
    {
      "id": "prod_123",
      "name": "Bordo Suyuqligi",
      "price": 15000,
      "image_url": "https://...",
      "seller": "AgroSupply",
      "rating": 4.8
    }
  ],
  "is_mock": false
}
```

## Database Schema (MongoDB)

### scan_history Collection

```javascript
{
  _id: ObjectId,
  crop_name: "Olma",
  disease_name: "Apple Scab",
  confidence: 0.9234,
  treatment_advice: "Zararlangan barg...",
  result_image: "data:image/jpeg;base64,...",
  care_instructions: [
    "Kuzda barcha...",
    "Bahorda Bordo..."
  ],
  watering_advice: "Barglarni ho'llamay...",
  development_stages: ["1. Kurtaklash...", "2. Gullash..."],
  products: [{...}, {...}],
  model_used: "apple_disease_model_fixed.keras",
  created_at: ISODate("2026-05-16T10:30:45.123Z")
}
```

## File Structure

```
BMI/
├── backend/
│   ├── main.py                          ← FastAPI app entry point
│   ├── requirements.txt                 ← Dependencies (includes TensorFlow)
│   ├── utils.py                         ← DISEASE_INFO dictionary
│   ├── database_mongo.py                ← MongoDB utilities
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── local_model_service.py       ← Main prediction router
│   │   └── apple_disease_service.py     ← Apple model handler (NEW)
│   │
│   ├── models/
│   │   ├── apple_disease_model_fixed.keras  ← Keras model (MAIN MODEL)
│   │   ├── best_cotton.pt                   ← YOLO fallback
│   │   └── yolov8x.pt                       ← YOLO alternative
│   │
│   └── test_apple_model.py              ← Model testing script (NEW)
│
├── mobile/
│   └── src/
│       ├── screens/
│       │   ├── CameraScreen.js          ← Image capture
│       │   └── ResultScreen.js          ← Prediction display
│       └── api/
│           └── analysisService.js       ← API client
│
└── APPLE_DISEASE_MODEL_README.md        ← Integration guide (NEW)
```

## Integration Steps Summary

1. ✅ **Model File**: `apple_disease_model_fixed.keras` already in `models/`
2. ✅ **Dependencies**: Added TensorFlow, Keras, OpenCV to `requirements.txt`
3. ✅ **Backend Service**: Created `apple_disease_service.py` with full inference logic
4. ✅ **API Integration**: Updated `local_model_service.py` to use apple model
5. ✅ **Mobile Ready**: No changes needed - works with existing API
6. ✅ **Testing**: Created `test_apple_model.py` script
7. ⏳ **Python Environment**: Need Python 3.9-3.12 (currently 3.14)

## Next Steps

1. **Resolve Python Version**:
   ```bash
   python3.11 -m venv .venv-apple
   source .venv-apple/bin/activate
   cd backend && pip install -r requirements.txt
   ```

2. **Run Tests**:
   ```bash
   python test_apple_model.py
   ```

3. **Start Backend**:
   ```bash
   python main.py
   ```

4. **Test with Mobile App**:
   - Take/select apple leaf image
   - Verify results display correctly
   - Check MongoDB history is saved

---

**Complete! Ready for deployment once Python version is resolved.**
